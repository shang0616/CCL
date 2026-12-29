//! Deliberately finite external Chinese grammar and display. Sense selection,
//! scope, admission, corrections, retractions and text edits execute in CCL.
use super::{Program, Result, SENSE, Store, call, linked};
use std::{
    collections::BTreeMap,
    hash::{BuildHasher, RandomState},
};

pub(super) const HELP: &str = "初知 · 本地指认实验台\n原文 X甲X|X乙X   →   把青羽 X 改为 Y   →   第2个\n记住 第2个 / 记住 右边最外 / 更正 左边最近 / 撤回 #1 / 恢复 #1\n说话人 小林 / 约定版本 2 / 历史 / 查看 / 取消 / 帮助 / 退出\n只有逐字确认才会改变内存副本。仅指定 --state 文件时保存明确登记的约定。";
const NAMES: [&str; 6] = [
    "左边最近",
    "左边第二个",
    "左边最外",
    "右边最近",
    "右边第二个",
    "右边最外",
];
type Row = (i64, String, String, i64, i64, i64, i64);
#[derive(serde::Serialize, serde::Deserialize)]
#[serde(deny_unknown_fields)]
struct Profile {
    version: u8,
    records: Vec<Row>,
    check: u32,
}
fn checksum(rows: &[Row]) -> Result<u32> {
    Ok(serde_json::to_vec(rows)?
        .into_iter()
        .fold(0u32, |v, b| v.wrapping_mul(257).wrapping_add(b as u32 + 1)))
}
struct Preview {
    token: String,
    index: i64,
    after: String,
}
pub(super) struct Desk {
    program: Program,
    store: Store,
    records: Vec<Row>,
    speaker: String,
    version: i64,
    alias: String,
    doc: String,
    pending: Option<Preview>,
}

fn word(s: &str) -> bool {
    (1..=16).contains(&s.chars().count())
        && s.chars()
            .all(|c| c.is_ascii_alphanumeric() || c == '·' || ('一'..='鿿').contains(&c))
}
fn num(s: &str) -> Option<i64> {
    if s.len() > 3 || s.starts_with('0') || !s.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    s.parse().ok()
}
fn parse(line: &str) -> Option<[i64; 3]> {
    for (prefix, mode) in [("撤回", 4), ("恢复", 5)] {
        if let Some(n) = line.strip_prefix(prefix) {
            let n = n.trim_start();
            return Some([mode, 0, num(n.strip_prefix('#').unwrap_or(n))?]);
        }
    }
    let (mode, phrase) = [("记住", 2), ("更正", 3), ("本次", 1)]
        .iter()
        .find_map(|(p, k)| line.strip_prefix(p).map(|s| (*k, s.trim_start())))
        .unwrap_or((1, line));
    if let Some(i) = NAMES.iter().position(|s| *s == phrase) {
        return Some([mode, 1, i as i64]);
    }
    let n = phrase.strip_prefix('第').unwrap_or(phrase);
    let n = n.strip_suffix('X').unwrap_or(n).strip_suffix('个')?;
    let ordinal = if n.chars().count() == 1 {
        "一二三四五六七八九十"
            .chars()
            .position(|c| n.starts_with(c))
            .map(|i| i as i64 + 1)
            .or_else(|| num(n))?
    } else {
        num(n)?
    };
    Some([mode, 0, ordinal - 1])
}
fn target(s: &str) -> Option<&str> {
    let t = s
        .strip_prefix('把')?
        .strip_suffix('Y')?
        .trim_end_matches(' ');
    let name = t
        .strip_suffix("改为")
        .or_else(|| t.strip_suffix("改成"))?
        .trim_end_matches(' ')
        .strip_suffix('X')?
        .trim_end_matches(' ');
    word(name).then_some(name)
}
fn key(names: &mut BTreeMap<String, i64>, s: &str) -> i64 {
    let next = names.len() as i64 + 1;
    *names.entry(s.to_owned()).or_insert(next)
}

impl Desk {
    pub(super) fn new(store: Store) -> Result<Self> {
        let records: Vec<Row> = if let Some(b) = &store.prior {
            let saved: Profile = serde_json::from_slice(b)?;
            if saved.version != 1
                || saved.records.is_empty()
                || saved.check != checksum(&saved.records)?
            {
                return Err("约定档案版本或校验错误".into());
            }
            saved.records
        } else {
            vec![]
        };
        if records.len() > 256 || records.iter().any(|r| !word(&r.1) || !word(&r.2)) {
            return Err("约定档案无效".into());
        }
        let desk = Self {
            store,
            records,
            speaker: "访客".into(),
            alias: String::new(),
            version: 1,
            doc: String::new(),
            pending: None,
            program: linked(SENSE, "\nfn main():", include_str!("desk.cclng"))?,
        };
        desk.review([0, 0, 0])?;
        Ok(desk)
    }
    fn review(&self, request: [i64; 3]) -> Result<Vec<i64>> {
        let mut names = BTreeMap::new();
        let left = self
            .doc
            .chars()
            .take_while(|&c| c != '|' && c != '柳')
            .filter(|&c| c == 'X')
            .count() as i64;
        let right = self.doc.matches('X').count() as i64 - left;
        let mut frame = vec![
            5,
            key(&mut names, &self.speaker),
            key(&mut names, &self.alias),
            self.version,
            left,
            right,
            self.records.len() as i64,
        ];
        for (kind, a, b, v, l, r, z) in &self.records {
            frame.extend([
                *kind,
                key(&mut names, a),
                key(&mut names, b),
                *v,
                *l,
                *r,
                *z,
            ]);
        }
        frame.extend(request);
        let out = call(&self.program, &frame)?;
        match out.as_slice() {
            [1..=4] | [0, _, _, _, ..] => Ok(out),
            _ => Err("约定或 CCL 回执无效".into()),
        }
    }
    fn edited(&self, index: i64) -> Result<String> {
        let mut frame = vec![6, index];
        frame.extend(self.doc.chars().map(|c| c as i64));
        let out = call(&self.program, &frame)?;
        let mut expected: Vec<_> = self.doc.chars().collect();
        let Some((i, _)) = expected
            .iter()
            .enumerate()
            .filter(|(_, c)| **c == 'X')
            .nth(index as usize)
        else {
            return Err("无对应位置".into());
        };
        expected[i] = 'Y';
        if out.first() != Some(&(i as i64))
            || !out[1..]
                .iter()
                .copied()
                .eq(expected.iter().map(|&c| c as i64))
        {
            return Err("实写与地址复核不一致".into());
        }
        Ok(expected.into_iter().collect())
    }
    fn propose(&mut self, request: [i64; 3], history: bool) -> Result<String> {
        let out = self.review(request)?;
        let reason = match out[0] {
            1 => "没有这个位置。",
            2 => "此用法超出六种解释，保留原约定。",
            3 => "当前范围没有这条依据。",
            4 => "已达记录上限，保留原约定。",
            _ => "",
        };
        if !reason.is_empty() {
            return Ok(reason.into());
        }
        let end = 2 + 7 * out[1] as usize;
        let n = out[end] as usize;
        let roots = &out[end + 1..end + 1 + n];
        let choice = out[end + 1 + n];
        let mut note = String::new();
        if end > 2 {
            let mut next = self.records.clone();
            for row in out[2..end].chunks_exact(7) {
                if row[1] != 1
                    || row[2] != (if self.speaker == self.alias { 1 } else { 2 })
                    || row[3] != self.version
                {
                    return Err("范围不一致".into());
                }
                next.push((
                    row[0],
                    self.speaker.clone(),
                    self.alias.clone(),
                    row[3],
                    row[4],
                    row[5],
                    row[6],
                ));
            }
            let saved = Profile {
                version: 1,
                check: checksum(&next)?,
                records: next,
            };
            self.store.publish(serde_json::to_vec(&saved)?)?;
            self.records = saved.records;
            note = format!("已登记 #{}。", self.records.len());
        }
        if history {
            for (id, (k, p, a, v, l, r, z)) in self.records.iter().enumerate() {
                if *k < 2 && p == &self.speaker && a == &self.alias && *v == self.version {
                    let detail = if *k == 1 {
                        NAMES[*z as usize].to_string()
                    } else {
                        format!("左{l}右{r}时第{}个", z + 1)
                    };
                    let status = if roots.contains(&(id as i64 + 1)) {
                        "有效"
                    } else {
                        "已撤回"
                    };
                    note.push_str(&format!("#{} {detail} {status}\n", id + 1));
                }
            }
            return Ok(if note.is_empty() {
                "当前没有记录。".into()
            } else {
                note.trim_end().into()
            });
        }
        if !roots.is_empty() {
            note.push_str(&format!("依据 {roots:?}。"))
        }
        let senses = out[end + 2 + n..]
            .chunks_exact(2)
            .map(|pair| NAMES[pair[0] as usize])
            .collect::<Vec<_>>()
            .join("、");
        Ok(match choice {
            -1 => format!("{note}仍有歧义。{senses}。请指明从左第几个 X，或明确约定。"),
            -2 => format!("{note}依据冲突，请查看历史或更正。"),
            -3 => format!("{note}没有对应位置。"),
            i => {
                let after = self.edited(i)?;
                let token = format!("{:016x}", RandomState::new().hash_one((&self.doc, i)));
                let basis = if senses.is_empty() {
                    "仅按本次指认"
                } else {
                    &senses
                };
                let msg = format!(
                    "{note}{basis}。从左第 {} 个 X。\n预览  {after}\n同意请输入「确认 {token}」，也可取消。",
                    i + 1
                );
                self.pending = Some(Preview {
                    token,
                    index: i,
                    after,
                });
                msg
            }
        })
    }
    pub(super) fn respond(&mut self, line: &str) -> Result<String> {
        let previous = self.pending.take();
        self.store.current()?;
        if line.chars().count()>400 || line.chars().any(|c|c.is_control()||matches!(c,'\u{200b}'..='\u{200f}'|'\u{202a}'..='\u{202e}'|'\u{2060}'..='\u{206f}'|'\u{feff}')){
            self.alias.clear();return Ok("请使用单行短文本。".into())
        }
        let s = if line.trim_start().starts_with("原文") || line.trim_start().starts_with("确认")
        {
            line
        } else {
            line.trim().trim_end_matches('。').trim()
        };
        if s == "查看" {
            self.pending = previous;
            return Ok(format!(
                "{}，约定版本 {}，原文  {}",
                self.speaker, self.version, self.doc
            ));
        }
        if s == "帮助" {
            return Ok(HELP.into());
        }
        if matches!(s, "取消" | "无对应位置" | "没有对应位置") {
            self.alias.clear();
            return Ok("已取消。".into());
        }
        if s.starts_with("确认") {
            if let Some(p) = previous.filter(|p| s == format!("确认 {}", p.token)) {
                let actual = self.edited(p.index)?;
                if actual != p.after {
                    return Err("预览已变化".into());
                }
                self.doc = actual;
                self.alias.clear();
                return Ok(format!("已修改内存副本  {}", self.doc));
            }
            return Ok("确认码不匹配或已失效。".into());
        }
        if let Some(t) = s.strip_prefix("原文 ") {
            self.alias.clear();
            if t.chars().count() > 240
                || t.matches(['|', '柳']).count() != 1
                || !(1..=96).contains(&t.matches('X').count())
            {
                return Ok("需要一个 | 或柳，1 到 96 个 X，最长 240 字。".into());
            }
            self.doc = t.into();
            return Ok("已载入内存副本。".into());
        }
        if let Some(w) = s.strip_prefix("说话人 ").filter(|x| word(x)) {
            self.alias.clear();
            self.speaker = w.into();
            return Ok(format!("当前说话人 {w}"));
        }
        if let Some(v) = s.strip_prefix("约定版本 ").and_then(num) {
            self.alias.clear();
            self.version = v;
            return Ok(format!("约定版本 {v}"));
        }
        if self.doc.is_empty() {
            return Ok("请先载入原文。".into());
        }
        if let Some(w) = target(s) {
            self.alias = w.into();
            return self.propose([0, 0, 0], false);
        }
        if !self.alias.is_empty() {
            if s == "历史" {
                self.pending = previous;
                return self.propose([0, 0, 0], true);
            }
            if let Some(req) = parse(s) {
                return self.propose(req, false);
            }
        }
        self.alias.clear();
        Ok("请重新提出目标，例如“把青羽 X 改为 Y”。".into())
    }
}
