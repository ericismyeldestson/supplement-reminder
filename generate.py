#!/usr/bin/env python3
"""Generate 午餐补剂.shortcut - iOS Shortcut for supplement reminders"""
import plistlib
import uuid

def uid():
    return str(uuid.uuid4()).upper()

def wf_text(s):
    return {"Value": {"attachmentsByRange": {}, "string": s}, "WFSerializationType": "WFTextTokenString"}

def wf_out(name, ouuid):
    return {"Value": {"OutputName": name, "OutputUUID": ouuid, "Type": "ActionOutput"}, "WFSerializationType": "WFTextTokenAttachment"}

def wf_var(name):
    return {"Value": {"Type": "Variable", "VariableName": name}, "WFSerializationType": "WFTextTokenAttachment"}

FILE_PATH = "Shortcuts/zinc.txt"
actions = []

# ── 1. 尝试读取 zinc.txt ──────────────────────────────────────────────────────
u_file = uid()
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.documentpicker.get",
    "WFWorkflowActionParameters": {
        "UUID": u_file,
        "WFFileStorageService": "iCloud Drive",
        "WFGetFilePath": FILE_PATH,
        "WFShouldShowFilePicker": False,
        "SelectMultiple": False,
        "WFGetFileContinueOnError": True,
    }
})

# ── 2. If 文件有值 → 用文件内容，否则用默认日期 ──────────────────────────────
gu1 = uid()
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.conditional",
    "WFWorkflowActionParameters": {
        "GroupingIdentifier": gu1,
        "WFCondition": 4,       # has any value
        "WFControlFlowMode": 0,
        "WFInput": wf_out("File", u_file),
    }
})

# (if branch) set variable last_date = file content
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.setvariable",
    "WFWorkflowActionParameters": {
        "WFVariableName": "last_date",
        "WFInput": wf_out("File", u_file),
    }
})

# else
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.conditional",
    "WFWorkflowActionParameters": {"GroupingIdentifier": gu1, "WFControlFlowMode": 1}
})

# (else branch) text "2000-01-01"
u_def = uid()
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.gettext",
    "WFWorkflowActionParameters": {
        "UUID": u_def,
        "WFTextActionText": wf_text("2000-01-01"),
    }
})
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.setvariable",
    "WFWorkflowActionParameters": {
        "WFVariableName": "last_date",
        "WFInput": wf_out("Text", u_def),
    }
})

# end if
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.conditional",
    "WFWorkflowActionParameters": {"GroupingIdentifier": gu1, "WFControlFlowMode": 2}
})

# ── 3. 获取当前日期 ───────────────────────────────────────────────────────────
u_today = uid()
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.date",
    "WFWorkflowActionParameters": {"UUID": u_today}
})

# ── 4. 计算距上次服锌的天数 ───────────────────────────────────────────────────
u_diff = uid()
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.gettimebetweendates",
    "WFWorkflowActionParameters": {
        "UUID": u_diff,
        "WFTimeUntilUnit": "Days",
        "WFTimeUntilFromDate": wf_var("last_date"),   # 起点：上次服锌
        "WFInput": wf_out("Date", u_today),            # 终点：今天
    }
})

# ── 5. If 天数 >= 2 → 今天是锌日 ─────────────────────────────────────────────
gu2 = uid()
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.conditional",
    "WFWorkflowActionParameters": {
        "GroupingIdentifier": gu2,
        "WFCondition": 9,           # >=
        "WFControlFlowMode": 0,
        "WFInput": wf_out("Time Between Dates", u_diff),
        "WFNumberValue": "2",
    }
})

# ── 锌日通知 ──────────────────────────────────────────────────────────────────
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.notification",
    "WFWorkflowActionParameters": {
        "WFNotificationActionTitle": "💊 午餐补剂时间",
        "WFNotificationActionBody": wf_text(
            "✅ D3+K2\n"
            "✅ CoQ10（200mg）\n"
            "✅ 维C+槲皮素\n"
            "✅ 镁 2片（200mg）\n"
            "──────────────\n"
            "🔶 今天可吃锌（50mg）\n"
            "• 白肉/猪肉 → 吃\n"
            "• 红肉（牛/羊）→ 跳过\n"
            "• 早餐有豆浆 → 午餐后2h再吃"
        ),
        "WFNotificationActionSound": False,
    }
})

# ── 询问是否吃了锌 ────────────────────────────────────────────────────────────
gu3 = uid()
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.choosefrommenu",
    "WFWorkflowActionParameters": {
        "GroupingIdentifier": gu3,
        "WFControlFlowMode": 0,
        "WFMenuPrompt": "今天吃锌了吗？",
        "WFMenuItems": ["吃了 ✓", "跳过"],
    }
})

# 菜单项 1：吃了 → 保存今天日期
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.choosefrommenu",
    "WFWorkflowActionParameters": {
        "GroupingIdentifier": gu3,
        "WFControlFlowMode": 1,
        "WFMenuItemTitle": "吃了 ✓",
    }
})

# Format today as YYYY-MM-DD
u_fmt = uid()
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.format.date",
    "WFWorkflowActionParameters": {
        "UUID": u_fmt,
        "WFDateFormatStyle": "Custom",
        "WFDateFormat": "yyyy-MM-dd",
        "WFDate": wf_out("Date", u_today),
    }
})

# Save to zinc.txt
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.documentpicker.save",
    "WFWorkflowActionParameters": {
        "WFFileStorageService": "iCloud Drive",
        "WFSaveFileOverwrite": True,
        "WFInput": wf_out("Date", u_fmt),
        "WFFilePath": FILE_PATH,
    }
})

# 菜单项 2：跳过
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.choosefrommenu",
    "WFWorkflowActionParameters": {
        "GroupingIdentifier": gu3,
        "WFControlFlowMode": 1,
        "WFMenuItemTitle": "跳过",
    }
})

# End Menu
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.choosefrommenu",
    "WFWorkflowActionParameters": {"GroupingIdentifier": gu3, "WFControlFlowMode": 2}
})

# ── Else：今天跳过锌 ──────────────────────────────────────────────────────────
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.conditional",
    "WFWorkflowActionParameters": {"GroupingIdentifier": gu2, "WFControlFlowMode": 1}
})

actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.notification",
    "WFWorkflowActionParameters": {
        "WFNotificationActionTitle": "💊 午餐补剂时间",
        "WFNotificationActionBody": wf_text(
            "✅ D3+K2\n"
            "✅ CoQ10（200mg）\n"
            "✅ 维C+槲皮素\n"
            "✅ 镁 2片（200mg）\n"
            "──────────────\n"
            "⏭️ 今天跳过锌（隔天规则）"
        ),
        "WFNotificationActionSound": False,
    }
})

# End If
actions.append({
    "WFWorkflowActionIdentifier": "is.workflow.actions.conditional",
    "WFWorkflowActionParameters": {"GroupingIdentifier": gu2, "WFControlFlowMode": 2}
})

# ── 构建 Shortcut plist ───────────────────────────────────────────────────────
shortcut = {
    "WFWorkflowActions": actions,
    "WFWorkflowClientVersion": "1300.52",
    "WFWorkflowHasOutputFallback": False,
    "WFWorkflowHasShortcutInputVariables": False,
    "WFWorkflowIcon": {
        "WFWorkflowIconGlyphNumber": 59511,
        "WFWorkflowIconStartColor": 431817727,
    },
    "WFWorkflowImportQuestions": [],
    "WFWorkflowInputContentItemClasses": [],
    "WFWorkflowMinimumClientVersion": 900,
    "WFWorkflowMinimumClientVersionString": "900",
    "WFWorkflowName": "午餐补剂",
    "WFWorkflowNoInputBehavior": {"Name": "RunNormally", "Parameters": {}},
    "WFWorkflowOutputContentItemClasses": [],
    "WFWorkflowTypes": [],
}

out_path = "E:/shortcuts_project/午餐补剂.shortcut"
with open(out_path, "wb") as f:
    plistlib.dump(shortcut, f, fmt=plistlib.FMT_XML)

print(f"Generated: {out_path}")
print(f"Actions: {len(actions)}")
