use super::*;
use std::sync::atomic::{AtomicU64, Ordering};

fn fresh() -> PathBuf {
    static N: AtomicU64 = AtomicU64::new(0);
    let dir = env::temp_dir().join(format!(
        "chuzhi-{}-{}-{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos(),
        N.fetch_add(1, Ordering::Relaxed)
    ));
    fs::create_dir(&dir).unwrap();
    dir.join("状态 state.json")
}

#[test]
fn memory_and_file_port_agree_including_failures() -> Result<()> {
    let file = fresh();
    let p = compile(
        "#!ccl locale=en\nfn main():\n    let a = read_ints()\n    let b = read_ints()\n    print(sum(a))\n    print(sum(b))\n",
    )?;
    let cases = [
        b"-2\n7\r\n".to_vec(),
        vec![],
        vec![255],
        b"x\n".to_vec(),
        b"9223372036854775807\n1\n".to_vec(),
        b"1\n".repeat(10001),
        vec![48; 1_048_577],
        b"-9223372036854775808\n".to_vec(),
    ];
    for bytes in cases {
        fs::write(&file, &bytes)?;
        let disk = ccl::interpreter::execute_with_input(&p, Limits::default(), Some(file.clone()));
        let mem = execute_with_snapshot(&p, Limits::default(), bytes);
        assert_eq!(disk.output, mem.output);
        assert_eq!(disk.stats.steps, mem.stats.steps);
        assert_eq!(disk.stats.peak_bytes, mem.stats.peak_bytes);
        assert_eq!(mem.stats.live_buffers, 0);
        assert_eq!(disk.fault.map(|x| x.code), mem.fault.map(|x| x.code));
    }
    let ignore = compile("fn main():\n    print(9)\n")?;
    assert_eq!(
        execute_with_snapshot(&ignore, Limits::default(), vec![0; 1_048_577]).output,
        ["9"]
    );
    Ok(())
}

#[test]
fn relay_continuation_unchanged() -> Result<()> {
    let p = compile(RELAY)?;
    let mut current = include_str!("../relay/start.ints").to_owned();
    for id in 1..=4 {
        let observed = execute_with_snapshot(
            &p,
            Limits {
                steps: 1_500_000,
                ..Limits::default()
            },
            current.into_bytes(),
        );
        assert!(observed.fault.is_none());
        current = observed.output.join("\n") + "\n";
        let expected = fs::read_to_string(format!("docs/evidence/relay/direct-01/{id}.ints"))?;
        assert_eq!(expected.replace("\r\n", "\n"), current);
    }
    Ok(())
}

#[test]
fn late_evidence_controls_and_locality() -> Result<()> {
    let file = fresh();
    let open = |auth| Live::open(Store::open(Some(file.clone()))?, auth);
    let mut c = open(false)?;
    let first = [0, 1, 42, 5, 1, 4, 1, 2, 3, 4, 5, 17];
    assert_eq!(c.turn(&first)?, [1, 1, 42, 5, 7, 1, 7, 0, -1, 0]);
    let initial = fs::read(&file)?;
    assert_eq!(c.turn(&first)?[1], 3);
    let receipt = [1, 2, 42, 5, 1, 1, 2, 3, 4, 5, 17];
    assert_eq!(c.turn(&receipt)?[1], 4);
    assert_eq!(c.turn(&[1, 0, 42, 6])?[1], 6);
    assert_eq!(c.turn(&[1, 1, 44, 1, 2, 1, 0, 0, 2, 0, 0, 0])?[1], 5);
    assert_eq!(fs::read(&file)?, initial);
    assert!(open(true).is_err());
    drop(c);
    let mut c = open(true)?;
    assert_eq!(c.turn(&receipt)?, [2, 1, 42, 5, 7, 1, 7, 2, 17, 1]);
    let before = fs::read(&file)?;
    assert_eq!(c.turn(&[2, 2, 42, 5, 1, 1, 2, 3, 4, 5, 17])?[1], 2);
    assert_eq!(c.turn(&[2, 2, 42, 5, 1, 1, 2, 3, 4, 5, 19])?[1], 7);
    assert_eq!(fs::read(&file)?, before);
    let unrelated = c.turn(&[2, 1, 9, 1, 2, 4, 1, 0, 0, -1, 0, 1])?;
    assert_eq!(
        c.turn(&[3, 2, 42, 5, 2, 2, 2, 3, 4, 5, 17])?[7..],
        [3, -1, 3]
    );
    assert_eq!(c.turn(&[4, 3, 42, 5, 1])?[7..], [2, 17, 2]);
    assert_eq!(c.turn(&[5, 2, 42, 5, 1, 1, 2, 3, 4, 5, 17])?[1], 2);
    assert_eq!(c.turn(&[5, 3, 42, 5, 2])?[7..], [0, -1, 0]);
    assert_eq!(c.turn(&[6, 4, 42, 5, 2])?[7..], [2, 17, 2]);
    assert_eq!(c.turn(&[7, 4, 42, 5, 1])?[7..], [3, -1, 3]);
    assert_eq!(c.turn(&[8, 0, 9, 1])?[2..], unrelated[2..]);
    assert_eq!(
        c.turn(&[8, 1, 42, 6, 1, 0, 6, 5, 4, 3, 2, 1])?[7..],
        [0, -1, 0]
    );
    assert_eq!(c.turn(&[9, 3, 42, 5, 2])?[1], 6);
    assert_eq!(c.turn(&[9, 0, 42, 5])?[7..], [3, -1, 3]);
    drop(c);
    let other = fresh();
    fs::write(&other, initial)?;
    let mut alternate = Live::open(Store::open(Some(other))?, true)?;
    assert_eq!(
        alternate.turn(&[1, 2, 42, 5, 1, 1, 2, 3, 4, 5, 7])?[7..],
        [1, 7, 1]
    );
    Ok(())
}

// Distinct oracle: first compute the complete mathematical result by sorting
// or a set of observed signs. A retraction edits membership, never the old value.
#[test]
fn independent_prefixes_both_domains_all_devices() -> Result<()> {
    let mut c = Live::open(Store::open(None)?, true)?;
    let mut rev = 0;
    for (domain, values) in [(1, [2, 3, 12, 4, 3, 1]), (2, [-1, 0, 0, 0, 1, 0])] {
        for implementation in 0..5 {
            let id = domain * 10 + implementation;
            let mut data = vec![rev, 1, id, 1, domain, implementation];
            data.extend(values);
            let row = c.turn(&data)?;
            rev += 1;
            let result = |mut xs: Vec<i64>| {
                xs.sort();
                if domain == 1 {
                    *xs.last().unwrap()
                } else {
                    xs.contains(&1) as i64 + 2 * xs.contains(&-1) as i64
                }
            };
            let device = |shift: usize| {
                let mut v = values;
                if shift == 6 {
                    v.reverse()
                } else {
                    v.rotate_left(shift)
                };
                let mut r = result(match implementation {
                    1 => v[..3].to_vec(),
                    2 => vec![v[0], v[2], v[4]],
                    3 => v[1..].to_vec(),
                    _ => v.to_vec(),
                });
                if implementation == 4 {
                    r = if domain == 1 { r.min(7) } else { r % 2 }
                }
                r
            };
            let base = device(0);
            assert_eq!(row[4], base);
            assert!((1..=6).contains(&row[5]));
            assert_eq!(row[6], device(row[5] as usize));
            let actual = result(values.to_vec());
            let mut history = Vec::new();
            for (op, port) in [(2, 1), (2, 2), (3, 1), (3, 2), (4, 1), (4, 2)] {
                let mut packet = vec![rev, op, id, 1, port];
                if op == 2 {
                    packet.extend(values)
                }
                history.push((op, port));
                let mut mask = 0;
                for &(action, root) in &history {
                    if action == 3 {
                        mask &= !root
                    } else {
                        mask |= root
                    }
                }
                let status = if mask == 0 {
                    0
                } else if actual == base {
                    1
                } else {
                    2
                };
                let expected = [status, if mask == 0 { -1 } else { actual }, mask];
                let answer = c.turn(&packet)?;
                rev += 1;
                assert_eq!(answer[0..2], [rev, 1]);
                assert_eq!(answer[7..], expected);
                assert_eq!(c.turn(&[rev, 0, id, 1])?[7..], expected);
            }
        }
    }
    Ok(())
}

#[test]
fn malformed_packets_never_publish() -> Result<()> {
    let mut c = Live::open(Store::open(None)?, true)?;
    for len in 0..16 {
        for word in [i64::MIN, -1, 0, 1, 2, 3, 4, 5, i64::MAX] {
            let mut request = vec![word; len];
            if len > 0 {
                request[0] = 0
            }
            if len == 12 && word == 1 {
                // This uniform packet actually encodes a legal all-ones task.
                let mut valid = Live::open(Store::open(None)?, true)?;
                assert_eq!(valid.turn(&request)?, [1, 1, 1, 1, 1, 1, 1, 0, -1, 0]);
                continue;
            }
            let reply = c.turn(&request)?;
            assert!(matches!(reply[1], 5 | 6), "{request:?} => {reply:?}");
            assert!(c.state.is_empty());
        }
    }
    Ok(())
}

#[test]
fn journal_limit_and_corruption() -> Result<()> {
    let file = fresh();
    let open = || Live::open(Store::open(Some(file.clone()))?, true);
    let mut c = open()?;
    // Synthesize a valid prefix at the capacity boundary for the bounded check.
    let mut state = vec![420, 1, 319];
    for i in 1..320 {
        state.extend([1, i, 1, 1, 0, 1, 2, 3, 4, 5, 6])
    }
    let stamp = state
        .iter()
        .fold(0, |v, &w| (v * 257 + w + 2) % 1_000_000_007);
    state.push(stamp);
    c.state = state;
    assert_eq!(
        c.turn(&[319, 1, 320, 1, 1, 0, 6, 6, 6, 6, 6, 6])?[0..2],
        [320, 1]
    );
    assert_eq!(c.turn(&[320, 1, 321, 1, 1, 0, 6, 6, 6, 6, 6, 6])?[1], 8);
    assert_eq!(c.turn(&[320, 0, 1, 1])?[4], 6);
    let mut bad = c.state;
    drop(c.store);
    bad[9] = 4;
    for bytes in [
        serde_json::to_vec(&bad)?,
        b"[]".to_vec(),
        b"[420,1".to_vec(),
        vec![],
        vec![b'0'; 131073],
    ] {
        fs::write(&file, &bytes)?;
        assert!(open().is_err());
        assert_eq!(fs::read(&file)?, bytes)
    }
    Ok(())
}

#[test]
fn stale_external_update_and_interrupted_draft() -> Result<()> {
    let file = fresh();
    let mut c = Live::open(Store::open(Some(file.clone()))?, false)?;
    c.turn(&[0, 1, 1, 1, 1, 0, 1, 2, 3, 4, 5, 6])?;
    let before = fs::read(&file)?;
    let draft = format!("{}.{}.new", file.display(), std::process::id());
    fs::write(draft, b"interrupted")?;
    assert!(c.turn(&[1, 1, 2, 1, 1, 0, 1, 2, 3, 4, 5, 6]).is_err());
    assert_eq!(fs::read(&file)?, before);
    drop(c);
    let mut c = Live::open(Store::open(Some(file.clone()))?, true)?;
    assert_eq!(c.turn(&[1, 0, 1, 1])?[0], 1);
    fs::write(&file, b"outside")?;
    assert!(c.turn(&[1, 2, 1, 1, 1, 1, 2, 3, 4, 5, 6]).is_err());
    assert_eq!(fs::read(&file)?, b"outside");
    Ok(())
}

#[test]
fn desk_scope_learning_preview_and_confirmation() -> Result<()> {
    let file = fresh();
    let open = || desk::Desk::new(Store::open(Some(file.clone()))?);
    let mut d = open()?;
    d.respond("原文 |XX")?;
    assert!(d.respond("把青羽 X 改为 Y")?.contains("歧义"));
    assert!(d.respond("记住 第二个")?.contains("|XY"));
    d.respond("原文 |XXX")?;
    assert!(d.respond("把青羽X改成Y")?.contains("歧义"));
    assert!(d.respond("记住 右边最外")?.contains("|XXY"));
    assert!(!fs::read_to_string(&file)?.contains("|XX"));
    drop(d);
    let mut d = open()?;
    assert!(!d.respond("查看")?.contains("|XXX"));
    d.respond("原文 乙🐱柳甲XXXX")?;
    let preview = d.respond("把青羽 X 改为 Y")?;
    assert!(preview.contains("乙🐱柳甲XXXY"));
    let approval = preview
        .split_once('「')
        .unwrap()
        .1
        .split_once('」')
        .unwrap()
        .0;
    assert!(d.respond("查看")?.contains("XXXX"));
    assert!(d.respond(approval)?.contains("已修改内存副本"));
    assert!(d.respond(approval)?.contains("失效"));
    d.respond("原文 乙🐱柳甲XXXX")?;
    d.respond("把青羽 X 改为 Y")?;
    let before = fs::read(&file)?;
    assert!(d.respond("更正 第3个")?.contains("保留原约定"));
    assert_eq!(fs::read(&file)?, before);
    assert!(d.respond("更正 右边最近")?.contains("甲YXXX"));
    assert!(d.respond("恢复 #2")?.contains("冲突"));
    assert!(d.respond("撤回 2")?.contains("甲YXXX"));
    assert!(d.respond("历史")?.contains("已撤回"));
    d.respond("说话人 乙")?;
    assert!(d.respond("把青羽 X 改为 Y")?.contains("歧义"));
    assert!(d.respond("恢复 2")?.contains("当前范围没有"));
    d.respond("说话人 访客")?;
    d.respond("约定版本 2")?;
    assert!(d.respond("把青羽 X 改为 Y")?.contains("歧义"));
    assert!(d.respond("恢复 #1")?.contains("当前范围没有"));
    Ok(())
}

#[test]
fn desk_denies_old_preview_and_invalid_profile() -> Result<()> {
    let file = fresh();
    let open = || desk::Desk::new(Store::open(Some(file.clone()))?);
    let mut d = open()?;
    d.respond("原文 X|X")?;
    d.respond("把雨 X 改为 Y")?;
    let preview = d.respond("第1个X")?;
    let approval = preview
        .split_once('「')
        .unwrap()
        .1
        .split_once('」')
        .unwrap()
        .0;
    assert!(d.respond(&format!("{approval} "))?.contains("失效"));
    assert!(d.respond(approval)?.contains("失效"));
    let preview = d.respond("记住 右边最近")?;
    let approval = preview
        .split_once('「')
        .unwrap()
        .1
        .split_once('」')
        .unwrap()
        .0;
    d.respond("原文 |XXX")?;
    assert!(d.respond(approval)?.contains("失效"));
    drop(d);
    let stale = fs::read_to_string(&file)?
        .replace("最近", "最外")
        .replace("访客", "别名");
    fs::write(&file, stale)?;
    assert!(open().is_err());
    Ok(())
}
