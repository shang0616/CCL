// Independent Rust algorithm reference. 100000/2 are generated build inputs.
use std::{cell::RefCell, rc::Rc, time::Instant};
const N: usize = 100000;
const TASK: usize = 2;
#[derive(Default)]
struct Stats { attempts:usize, allocations:usize, freed:usize, live:usize, bytes:usize, peak:usize, copied:usize }
struct Data { v:Vec<i64>, stats:Rc<RefCell<Stats>> }
impl Data {
    fn new(n:usize,s:&Rc<RefCell<Stats>>,quota:usize,fail:usize)->Result<Self,&'static str>{
        let mut state=s.borrow_mut();state.attempts+=1;
        let bytes=n.checked_mul(8).ok_or("E_QUOTA")?;
        if bytes>quota.saturating_sub(state.bytes){return Err("E_QUOTA");}
        if fail==state.attempts {return Err("E_ALLOC");}
        let mut v=Vec::new();v.try_reserve_exact(n).map_err(|_|"E_ALLOC")?;v.resize(n,0);
        state.allocations+=1;state.live+=1;state.bytes+=bytes;state.peak=state.peak.max(state.bytes);
        Ok(Self{v,stats:Rc::clone(s)})
    }
    fn get(&self,i:usize)->Result<i64,&'static str>{self.v.get(i).copied().ok_or("E_BOUNDS")}
    fn set(&mut self,i:usize,n:i64)->Result<(),&'static str>{*self.v.get_mut(i).ok_or("E_BOUNDS")?=n;Ok(())}
}
impl Drop for Data {fn drop(&mut self){let mut s=self.stats.borrow_mut();s.live-=1;s.bytes-=self.v.len()*8;s.freed+=1;}}
fn add(a:i64,b:i64)->Result<i64,&'static str>{a.checked_add(b).ok_or("E_OVERFLOW")}
fn mul(a:i64,b:i64)->Result<i64,&'static str>{a.checked_mul(b).ok_or("E_OVERFLOW")}
fn div(a:i64,b:i64)->Result<i64,&'static str>{if b==0{return Err("E_DIV_ZERO");}a.checked_div(b).ok_or("E_OVERFLOW")}
fn step(steps:&mut u64,limit:u64)->Result<(),&'static str>{if *steps>=limit{return Err("E_STEPS");}*steps+=1;Ok(())}
fn total(a:&Data,steps:&mut u64,limit:u64)->Result<i64,&'static str>{let mut r=0;for i in 0..a.v.len(){step(steps,limit)?;r=add(r,a.get(i)?)?;}Ok(r)}
fn output(out:&mut Vec<String>,value:String,limit:usize)->Result<(),&'static str>{
    let bytes=out.iter().map(|s|s.len()+1).sum::<usize>();
    if value.len()+1>limit.saturating_sub(bytes){return Err("E_OUTPUT");}out.push(value);Ok(())
}
fn main(){
    let mut which="normal".to_owned();let mut quota=8_000_000;let mut fail=0;let mut limit=1_000_000;
    let mut output_limit=65536;let args=std::env::args().skip(1).collect::<Vec<_>>();
    if args.len()%2!=0{std::process::exit(2);}
    for pair in args.chunks(2){if pair[0]=="--case"{which=pair[1].clone();continue;}
        let n=pair[1].parse::<u64>().unwrap_or_else(|_|std::process::exit(2));
        match pair[0].as_str(){"--quota-bytes"=>quota=n as usize,"--fail-allocation"=>fail=n as usize,"--steps"=>limit=n,"--output-bytes"=>output_limit=n as usize,_=>std::process::exit(2)}
    }
    let stats=Rc::new(RefCell::new(Stats::default()));let mut out=Vec::new();let mut steps=0;
    let start=Instant::now();
    let result=(||->Result<(),&'static str>{
        if which=="strict-f64"{
            let a=1e16+1.0;let x=std::hint::black_box(1.0000000074505806_f64);let y=0.9999999925494194;
            let p=x*y;let zero=std::hint::black_box(0.0_f64);let nan=zero/zero;
            for b in [a-1e16==0.0,p-1.0==0.0,nan!=nan,1.0/-zero<0.0]{output(&mut out,b.to_string(),output_limit)?;}return Ok(());
        }
        if which!="normal"{
            let mut a=Data::new(1,&stats,quota,fail)?;a.set(0,1)?;output(&mut out,"7".into(),output_limit)?;
            match which.as_str(){
                "overflow"=>{output(&mut out,add(i64::MAX,1)?.to_string(),output_limit)?;},
                "divzero"=>{output(&mut out,div(1,std::hint::black_box(0))?.to_string(),output_limit)?;},
                "bounds"=>{output(&mut out,a.get(1)?.to_string(),output_limit)?;},
                "allocate"=>{let mut b=Data::new(1,&stats,quota,fail)?;step(&mut steps,limit)?;b.set(0,a.get(0)?)?;stats.borrow_mut().copied+=1;output(&mut out,total(&b,&mut steps,limit)?.to_string(),output_limit)?;},
                _=>return Err("E_NATIVE_CASE"),
            }return Ok(());
        }
        let mut a=Data::new(N,&stats,quota,fail)?;
        for i in 0..N{step(&mut steps,limit)?;a.set(i,i as i64)?;}
        if TASK==0{output(&mut out,total(&a,&mut steps,limit)?.to_string(),output_limit)?;return Ok(());}
        let mut b=Data::new(N,&stats,quota,fail)?;
        for i in 0..N{step(&mut steps,limit)?;b.set(i,a.get(i)?)?;stats.borrow_mut().copied+=1;}
        if TASK==2{output(&mut out,total(&b,&mut steps,limit)?.to_string(),output_limit)?;output(&mut out,total(&a,&mut steps,limit)?.to_string(),output_limit)?;return Ok(());}
        for i in 0..N{step(&mut steps,limit)?;b.set(i,add(mul(b.get(i)?,2)?,1)?)?;}
        let mut filtered=Data::new(N,&stats,quota,fail)?;
        for i in 0..N{step(&mut steps,limit)?;filtered.set(i,i as i64)?;}
        let mut count=0;
        for i in 0..N{step(&mut steps,limit)?;let v=b.get(i)?;if v%3==0{filtered.set(count as usize,v)?;count=add(count,1)?;}}
        let mut sum=0;let mut i=0;
        while i<count{step(&mut steps,limit)?;sum=add(sum,filtered.get(i as usize)?)?;i=add(i,1)?;}
        output(&mut out,sum.to_string(),output_limit)?;output(&mut out,count.to_string(),output_limit)?;Ok(())
    })();
    let elapsed=start.elapsed().as_nanos();let s=stats.borrow();
    let fault=result.err().map_or("null".into(),|code|format!("{{\"code\":\"{code}\"}}"));
    print!("{{\"output\":[{}],\"kernel_ns\":{},\"stats\":{{\"steps\":{},\"allocation_attempts\":{},\"allocations\":{},\"live_buffers\":{},\"live_bytes\":{},\"peak_bytes\":{},\"freed_buffers\":{},\"explicit_copy_elements\":{}}},\"fault\":{}}}\n",out.iter().map(|s|format!("\"{s}\"")).collect::<Vec<_>>().join(","),elapsed,steps,s.attempts,s.allocations,s.live,s.bytes,s.peak,s.freed,s.copied,fault);
    if result.is_err(){std::process::exit(1);}
}
