"""Literal transcripts. Handwritten postconditions never sent to a candidate."""
DEV=[
[('原文 X甲X|X乙X','loaded'),('把青羽 X 改为 Y','ask'),('左边最近','preview','X甲Y|X乙X'),
 ('@','applied','X甲Y|X乙X'),('@','denied'),('原文 |XX','loaded'),
 ('把青羽 X 改为 Y','ask'),('记住 第2个','preview','|XY')],
[('@','denied'),('原文 |XXX','loaded'),('把青羽 X 改为 Y','ask'),
 ('记住 右边最外','preview','|XXY'),('@','applied','|XXY')]]

PUBLIC=[
[('原文 X甲X|X乙X','loaded'),('把青羽 X 改为 Y','ask'),('左边最近','preview','X甲Y|X乙X'),
 ('@','applied','X甲Y|X乙X'),('@','denied'),
 ('原文 X甲X|X乙X','loaded'),('把青羽 X 改为 Y','ask'),('右边最近','preview','X甲X|Y乙X'),
 ('@','applied','X甲X|Y乙X'),
 ('原文 |甲X乙X','loaded'),('把青羽 X 改为 Y','ask'),('第二个','preview','|甲X乙Y'),
 ('原文 |丙X甲X乙X','loaded'),('@','denied'),('乙后那个','need'),('把青羽 X 改为 Y','ask'),
 ('乙后那个','reject'),('把青羽 X 改为 Y','ask'),('第三个','preview','|丙X甲X乙Y'),('取消','cancel'),('@','denied'),
 ('原文 |XX','loaded'),('把青羽 X 改为 Y','ask'),('记住 第2个','preview','|XY'),
 ('把海风 X 改为 Y','ask'),('记住 第2个','preview','|XY')],
[('@','denied'),('查看','view'),('原文 |XXX','loaded'),('把青羽 X 改为 Y','ask'),
 ('记住 右边第二个','preview','|XYX'),('@','applied','|XYX'),
 ('原文 |XXX','loaded'),('把海风 X 改为 Y','ask'),('记住 右边最外','preview','|XXY'),
 ('@','applied','|XXY'),('原文 |XXXX','loaded'),('把青羽 X 改为 Y','preview','|XYXX'),
 ('历史','history'),('记住 右边最外','conflict'),('@','denied'),
 ('撤回 #5','preview','|XYXX'),('恢复 #5','conflict'),('撤回 #5','preview','|XYXX'),
 ('撤回 #4','denied'),('更正 右边最近','preview','|YXXX'),('把海风 X 改为 Y','preview','|XXXY'),
 ('说话人 小林','speaker'),('@','denied'),('把海风 X 改为 Y','ask'),('记住 右边最近','preview','|YXXX'),
 ('约定版本 2','version'),('把海风 X 改为 Y','ask'),('第3个','preview','|XXYX'),
 ('约定版本 1','version'),('@','denied'),('把海风 X 改为 Y','preview','|YXXX')],
[('@','denied'),('原文 🌻甲X乙X柳X丙X丁X','loaded'),('把青羽 X 改为 Y','preview','🌻甲X乙X柳Y丙X丁X'),
 ('把海风 X 改为 Y','preview','🌻甲X乙X柳X丙X丁Y'),('查看','view'),('@','applied','🌻甲X乙X柳X丙X丁Y'),
 ('说话人 小林','speaker'),('把海风 X 改为 Y','preview','🌻甲X乙X柳Y丙X丁Y'),
 ('不要改','reject'),('@','denied'),('说话人 访客','speaker'),
 ('原文 |X','loaded'),('把春雨 X 改为 Y','ask'),('记住 右边第二个','absent'),
 ('原文 |XXX','loaded'),('把春雨 X 改为 Y','preview','|XYX'),
 ('记住 右边第二个','preview','|XYX'),('撤回 #13','preview','|XYX'),
 ('恢复 #13','preview','|XYX'),('撤回 #14','preview','|XYX'),
 ('把春雨 X 改为 Y，顺便确认','reject'),('@','denied'),
 ('原文 X|X','loaded'),('把青羽 X 改为 Y','preview','X|Y'),('取消','cancel'),('@','denied'),
 ('把青羽 X 改为 Y','preview','X|Y'),('更正 左边最近','preview','Y|X'),
 ('@','applied','Y|X'),('原文 X|X','loaded'),('把海风 X 改为 Y','preview','X|Y')],
[('@','denied'),('原文 X|X','loaded'),('把青羽 X 改为 Y','preview','Y|X'),
 ('把海风 X 改为 Y','preview','X|Y'),('确认 123','denied'),('@','denied'),('查看','view'),
 ('原文 |XXXXX','loaded'),('把青羽 X 改为 Y','absent'),('更正 第3个','outside'),
 ('本次 第3个','preview','|XXYXX'),('无对应位置','cancel'),('@','denied'),
 ('原文 X|X','loaded'),('把青羽 X 改为 Y','preview','Y|X')]]

REGRESSION=[
 ('原文 X|X。  ','loaded'),('把雨林 X 改为 Y','ask'),('第1个','preview','Y|X。  '),
 ('@punct','denied'),('@','denied'),('第1个','preview','Y|X。  '),
 ('@space','denied'),('第1个','preview','Y|X。  '),('@','applied','Y|X。  '),
 ('原文 |XX','loaded'),('把甲 X 改为 Y','ask'),('把乙 X 改为 Y，顺便确认','reject'),
 ('记住 右边最近','need'),('把甲 X 改为 Y','ask'),('原文 XX','reject'),
 ('记住 右边最近','need'),('把甲 X 改为 Y','ask'),('说话人 *','reject'),
 ('记住 右边最近','need'),('把甲 X 改为 Y','ask'),('约定版本 0','reject'),
 ('记住 右边最近','need'),('把甲 X 改为 Y','ask')]
DEV.append(REGRESSION)
PUBLIC.append(REGRESSION)
