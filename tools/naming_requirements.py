"""Track every clause of the immutable D13 input, without promoting its status."""
from pathlib import Path
import hashlib
import re

NAME = "CCL_文件命名与扩展名规范_v0.1.md"
HASH = "AAF5D2B5A3F76B04D523FC38441AAA4EB843E19377FA355791A0D21E089EF478"


def collect(root, template):
    path = root / NAME
    assert hashlib.sha256(path.read_bytes()).hexdigest().upper() == HASH
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    assert len(lines) == 455
    table_rows = set(range(15, 24)) | {41, 43, 45, 47} | set(range(302, 306))
    table_headers = {13,14,38,39,40,48,300,301}
    intros = {"示例：", "规则：", "用途：", "示意：", "推荐：", "项目清单示意：", "文件级指令示意：", "英文文件：", "编译器应：", "正式公开发布前，应检查：", "本次公开检索中："}
    units, records, refs = [], [], []
    i, section = 0, "0"
    while i < len(lines):
        line, start, kind = lines[i], i+1, "paragraph"
        heading = re.match(r"^#{1,3} (\d+(?:\.\d+)?)\.?\s", line)
        if line.startswith("#"):
            if heading:
                section = heading[1]
            end, kind = i+1, "heading"
        elif not line.strip() or re.fullmatch(r"-+", line.strip()):
            end, kind = i+1, "format"
        elif start in table_headers:
            end, kind = i+1, "table_header"
        elif start in table_rows:
            end, kind = i+1, "table_row"
        elif line.startswith("```"):
            j = i+1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            end, kind = min(j+1,len(lines)), "example"
        else:
            kind = "list_item" if re.match(r"^(?:-\s|\d+\.\s)", line) else "paragraph"
            j = i+1
            while j < len(lines) and lines[j].strip() and not re.match(r"^(?:#{1,3} |```|-\s|\d+\.\s)",lines[j]) and j+1 not in table_headers | table_rows:
                if re.fullmatch(r"-+",lines[j].strip()):
                    break
                j += 1
            end = j
        text = "\n".join(lines[i:end])
        flat = " ".join(text.split())
        classification = kind
        tracked = kind not in {"heading","format","table_header"}
        if 3 <= start <= 7:
            tracked, classification = False, "metadata"
        elif flat in intros:
            tracked, classification = False, "introduction"
        rid = f"FN-{start:04}" if tracked else None
        unit = dict(start=start,end=end,section=section,kind=kind,text=text,classification="tracked" if tracked else classification,requirement_id=rid)
        units.append(unit)
        if tracked:
            chapter = int(section.split(".")[0])
            decision = "D02/D13" if chapter in {1,2,7,8,9,10,11,12} else "D08/D13" if chapter in {3,5} else "D05/D13" if chapter==4 else "D06/D13"
            phase = {1:"P0决定/P1输入",2:"P1前端/P2完整Unicode工具",3:"P1配置/P2依赖管理",4:"P1分流/P3完整IR工具",5:"P2模块/P3接口评估",6:"P3本机/P5设备",7:"P2语言包与文档工具",8:"P1 CLI/P2编辑器",9:"P0冲突/P2发布整合",10:"P0版本规则/P1–P2迁移",11:"P0 D13范围验收",12:"P0接受后生效"}[chapter]
            row = dict(template)
            row.update(id=rid,source_file=NAME,source_sha256=HASH,section="FILE."+section,source_start=str(start),source_end=str(end),category="D13文件命名推荐条款",status_scope="推荐条款/完整集成要求",
                requirement=flat,status="尚未实现",evidence="原规范已纳入；该条推荐不等于生产功能或Accepted。兼容观察和隔离模型必须与完整集成分开。",decision_ids=decision,
                planned_module="D13文件策略、D02前端/编辑器或对应后端/构建模块（待逐项实现）",implementation_evidence="无本条完整集成证据；不以文档/后缀副本代替实现。",
                validation_ids="V-FILE/V-GOV",acceptance="按本条原文及新规范§11的P0-D13阶段门提供范围明确的输入、结果、诊断与证据；未通过不Accepted。",
                phase=phase,spec_phase="新增命名规范§"+section,subset_phase="P0-D13推荐/隔离验证；S0生产策略未迁移",full_phase=phase,task_ids="P0-D13-01/P0-D13-10",
                owner="CCL工程实施者；D02负责前端/locale/路径/编辑器，D13负责文件策略",subset_status="推荐已记录；完整生产能力未验证",experiment_status="本条适用实验或工具验收待完成",goal_validation_status="D13未Accepted；没有全球唯一性证明",
                current_module="docs/adr/0013-file-naming-v1.md; docs/rfc/0002-file-types-and-locales-v1.md",test_ids="tools/verify_file_policy.py; tools/document_check.py",
                evidence_paths="docs/planning/d13-acceptance.json; docs/evidence/d13/policy-probe.json; docs/evidence/d13/ecosystem-snapshot.json",
                blocker="须完成相应范围验收和接受记录；不能由56项候选检查和3项兼容断言自动升级。",original_mapping_phase="新增D13",decision_status="Recommended baseline; not Accepted")
            compatible = start in {15,16,17,18,25,86,91,123,133,135,139,163,165,231,245,246,247,248,328,351,352}
            candidate = section in {"2.3","2.4","2.5","8.1","8.2","8.3","9.1","9.2","9.3"}
            if compatible or candidate:
                row.update(status="部分实现",subset_status="部分已有S0兼容或P0模型/文档；非完整集成",experiment_status="部分范围检查完成；见兼容/生产差距和覆盖限制",implementation_evidence="隔离原型/未改变的S0兼容观察，不是生产D13实现")
            if 424<=start<=433:
                row.update(task_ids=f"P0-D13-{start-423:02}",subset_status="以d13-acceptance.json逐门状态为准",blocker="本条阶段门尚未完成；D13保持Recommended")
            if start in {50,75,128,203,269,364,372,384,400,407,422,437,453} or start==433:
                row.update(status="已实现" if start in {50,364,372,384,407,433,453} else "部分实现",status_scope="推荐边界/文档流程",subset_status="状态/边界已记录，非功能达成",experiment_status="文档及状态核验",implementation_evidence="规范索引、ADR0013、RFC0002及状态门；不是编译器功能。")
            if kind=="example":
                row["category"]="D13未冻结示例/布局"
            records.append(row)
            refs.append(dict(source_file=NAME,source_sha256=HASH,start=start,end=end,requirement_id=rid))
        i = end
    index = dict(source_file=NAME,source_sha256=HASH,line_count=len(lines),decision="D13",decision_status="Recommended baseline; not Accepted",units=units)
    return records, refs, index
