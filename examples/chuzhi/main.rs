//! Offline S0 host. Terminal, physical permissions and file publication only.
//! Link historical CCL helpers by a checked source boundary until S0 has modules.
use ccl::{
    interpreter::{Limits, execute_with_snapshot},
    ir::Program,
};
use std::{
    env,
    fs::{self, File, OpenOptions},
    io::{self, BufRead, Read, Write},
    path::{Path, PathBuf},
};
mod desk;
#[cfg(test)]
mod tests;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
const RELAY: &str = include_str!("../relay/main.cclng");
const SENSE: &str = include_str!("../sensebook/main.cclng");
const MAX_FILE: u64 = 131072;

fn compile(source: &str) -> Result<Program> {
    ccl::compile(source, "en").map_err(|e| e.render(source, "embedded.cclng").into())
}
fn linked(source: &str, marker: &str, body: &str) -> Result<Program> {
    let (lib, _) = source
        .split_once(marker)
        .ok_or("embedded library boundary missing")?;
    compile(&format!("{lib}\n{body}"))
}
fn call(program: &Program, words: &[i64]) -> Result<Vec<i64>> {
    if words.len() > 10000 {
        return Err("frame too large".into());
    }
    let mut buf = Vec::new();
    for x in words {
        writeln!(buf, "{x}")?
    }
    let out = execute_with_snapshot(
        program,
        Limits {
            steps: 2_000_000,
            ..Limits::default()
        },
        buf,
    );
    if let Some(f) = out.fault {
        return Err(format!("{} {}", f.code, f.message).into());
    }
    Ok(out
        .output
        .iter()
        .map(|s| s.parse())
        .collect::<std::result::Result<_, _>>()?)
}

// One cooperating writer for the lifetime of this session. The lock survives
// publication by rename, but is released by the OS on process exit.
struct Store {
    file: Option<PathBuf>,
    _guard: Option<File>,
    prior: Option<Vec<u8>>,
}
fn load(path: &Path) -> Result<Option<Vec<u8>>> {
    match fs::symlink_metadata(path) {
        Ok(m) if m.is_file() && m.len() <= MAX_FILE => {}
        Ok(_) => return Err("expected bounded regular state file".into()),
        Err(e) if e.kind() == io::ErrorKind::NotFound => return Ok(None),
        Err(e) => return Err(e.into()),
    }
    let mut buf = Vec::new();
    File::open(path)?.take(MAX_FILE + 1).read_to_end(&mut buf)?;
    if buf.is_empty() || buf.len() > MAX_FILE as usize {
        return Err("empty or oversized state".into());
    }
    Ok(Some(buf))
}
impl Store {
    fn open(file: Option<PathBuf>) -> Result<Self> {
        let (mut guard, mut prior) = (None, None);
        if let Some(path) = &file {
            let mut lock = path.as_os_str().to_owned();
            lock.push(".lock");
            let f = OpenOptions::new()
                .read(true)
                .write(true)
                .create(true)
                .truncate(false)
                .open(lock)?;
            f.try_lock().map_err(|_| "state busy")?;
            prior = load(path)?;
            guard = Some(f);
        }
        Ok(Self {
            file,
            _guard: guard,
            prior,
        })
    }
    fn current(&self) -> Result<()> {
        if let Some(p) = &self.file {
            if load(p)? != self.prior {
                return Err("state changed outside this session".into());
            }
        }
        Ok(())
    }
    fn publish(&mut self, data: Vec<u8>) -> Result<()> {
        if let Some(p) = &self.file {
            if data.is_empty() || data.len() as u64 > MAX_FILE {
                return Err("state size limit".into());
            }
            let mut name = p.as_os_str().to_owned();
            name.push(format!(".{}.new", std::process::id()));
            let draft = PathBuf::from(name);
            let mut f = File::create_new(&draft)?;
            f.write_all(&data)?;
            f.sync_all()?;
            drop(f);
            self.current()?;
            fs::rename(&draft, p)?;
        }
        self.prior = Some(data);
        Ok(())
    }
}

struct Live {
    program: Program,
    store: Store,
    state: Vec<i64>,
    observe: bool,
}
impl Live {
    fn open(store: Store, observe: bool) -> Result<Self> {
        let state: Vec<i64> = match &store.prior {
            Some(raw) => serde_json::from_slice(raw)?,
            None => vec![],
        };
        if store.prior.is_some() && state.is_empty() {
            return Err("empty journal".into());
        }
        let engine = Self {
            program: linked(RELAY, "\nfn advance(", include_str!("live.cclng"))?,
            store,
            state,
            observe,
        };
        engine.apply(&[])?; // Validate on startup, including when stdin is empty.
        Ok(engine)
    }
    fn apply(&self, request: &[i64]) -> Result<Vec<i64>> {
        let mut frame = vec![self.state.len() as i64];
        frame.extend_from_slice(&self.state);
        frame.push(self.observe as i64);
        frame.extend_from_slice(request);
        let reply = call(&self.program, &frame)?;
        if reply.len() < 10 || (reply[1] == 1) != (reply.len() > 10) {
            return Err("invalid journal or response".into());
        }
        Ok(reply)
    }
    fn turn(&mut self, request: &[i64]) -> Result<Vec<i64>> {
        self.store.current()?;
        let mut reply = self.apply(request)?;
        if reply.len() > 10 {
            let next = reply.split_off(10);
            self.store.publish(serde_json::to_vec(&next)?)?;
            self.state = next;
        }
        Ok(reply)
    }
}

// The CCL checkpoint is also the next input. Pass it verbatim, including
// the completion bit. Never overwrite a previous queue with a new job.
fn relay(mut store: Store, start: &str) -> Result<()> {
    let bytes = match (&store.prior, start) {
        (Some(data), "-") => data.clone(),
        (Some(_), _) => return Err("queue already exists, use --relay -".into()),
        (None, "-") => return Err("no checkpoint to resume".into()),
        (None, name) => load(Path::new(name))?.ok_or("missing queue input")?,
    };
    let out = execute_with_snapshot(
        &compile(RELAY)?,
        Limits {
            steps: 1_500_000,
            ..Limits::default()
        },
        bytes,
    );
    if let Some(f) = out.fault {
        return Err(f.code.into());
    }
    if out.output.first().map(String::as_str) != Some("312") {
        return Err("queue rejected".into());
    }
    let data = (out.output.join("\n") + "\n").into_bytes();
    store.publish(data.clone())?;
    io::stdout().write_all(&data)?;
    Ok(())
}

fn lines(mut respond: impl FnMut(&str) -> Result<String>) -> Result<()> {
    let mut input = io::stdin().lock();
    let mut output = io::stdout().lock();
    loop {
        let mut line = String::new();
        let n = (&mut input).take(4097).read_line(&mut line)?;
        if n == 0 {
            return Ok(());
        }
        if n > 4096 {
            return Err("line limit".into());
        }
        let line = line.strip_suffix('\n').unwrap_or(&line);
        let line = line.strip_suffix('\r').unwrap_or(line);
        if line == "退出" {
            return Ok(());
        }
        writeln!(output, "{}", respond(line)?)?;
        output.flush()?;
    }
}

fn start() -> Result<()> {
    let args: Vec<_> = env::args().skip(1).collect();
    let mut path = None;
    let mut observe = false;
    let mut live = false;
    let mut demo = false;
    let mut queue = None;
    let mut iter = args.iter();
    while let Some(arg) = iter.next() {
        match arg.as_str() {
            "--relay" if queue.is_none() => {
                queue = Some(iter.next().ok_or("missing queue path or -")?)
            }
            "--live" => live = true,
            "--observe" => observe = true,
            "--demo" => demo = true,
            "--state" if path.is_none() => {
                path = Some(PathBuf::from(iter.next().ok_or("missing state path")?))
            }
            "--help" => {
                println!(
                    "chuzhi [--state FILE] [--live [--observe] | --relay INPUT_OR_DASH] | --demo\n{}",
                    desk::HELP
                );
                return Ok(());
            }
            _ => return Err("unknown option, see --help".into()),
        }
    }
    if demo && (live || path.is_some() || queue.is_some())
        || observe && !live
        || live && queue.is_some()
    {
        return Err("incompatible options".into());
    }
    let store = Store::open(path)?;
    if let Some(start) = queue {
        relay(store, start)
    } else if live {
        let mut engine = Live::open(store, observe)?;
        lines(|line| {
            let packet = line
                .split_ascii_whitespace()
                .map(str::parse::<i64>)
                .collect::<std::result::Result<Vec<_>, _>>()?;
            Ok(engine
                .turn(&packet)?
                .iter()
                .map(i64::to_string)
                .collect::<Vec<_>>()
                .join(" "))
        })
    } else {
        let mut desk = desk::Desk::new(store)?;
        if demo {
            for text in [
                "原文 |XX",
                "把青羽 X 改为 Y",
                "记住 第2个",
                "原文 |XXX",
                "把青羽 X 改为 Y",
                "记住 右边最外",
                "原文 |XXXX",
                "把青羽 X 改为 Y",
                "查看",
                "取消",
            ] {
                println!("› {text}\n{}", desk.respond(text)?);
            }
            return Ok(());
        }
        println!("{}", desk::HELP);
        lines(|line| desk.respond(line))
    }
}
fn main() {
    if let Err(e) = start() {
        eprintln!("已停止。{e}");
        std::process::exit(1)
    }
}
