# 风格目录

十八种头图，每种都能换成你的项目。画面由 `hero.py` 按一份配置生成，点图能看到完整的样例。

```bash
python3 <技能目录>/scripts/hero.py --new still > hero.json
python3 <技能目录>/scripts/hero.py hero.json hero.jpg --draft
```

第一条打印这种风格的常用字段。只留要改的，其余会用默认值。去掉 `--draft` 出正式图。

**所有风格都有的字段**

| 字段 | 作用 |
|:--|:--|
| `name` | 图里的名字，用 `\n` 换行 |
| `title` | 调名字的位置和字：`x`、`y`、`size`、`weight`、`font`、`color`、`spacing`、`vertical` 竖排、`pixel` 像素字。填 `null` 就不写字。`paper` 的名字印在纸上，不用这个字段 |
| `size` | 图的宽高，默认 `[1600, 800]` |

不要原样照搬样例。至少换掉名字、颜色和画面里的内容。

## 阳光静物 `still`

<a href="../examples/jiaojiao/README.md"><img src="../examples/jiaojiao/hero.jpg" width="100%" alt="阳光静物样例：浇浇"></a>

一面灰调的墙，一束穿过窗格的硬光，几件真东西。影子和主角一样重要。

**适合**生活、植物、家居、手作。要 Blender。样例的配置：[jiaojiao/hero.json](../examples/jiaojiao/hero.json)

| 字段 | 作用 |
|:--|:--|
| `things` | 摆什么。自带 `can` 水壶、`pilea` 镜面草、`fig` 橡皮树、`snake` 虎皮兰 |
| `wall` | 墙的颜色，挑带灰的 |
| `camera` | `[左右, 高低, 镜头]`。镜头数字越大越近 |

自带的只有植物。摆你自己的东西，要准备 `.glb` 模型：

```json
"things": [{"glb": "teapot.glb", "x": 4, "height": 2.4, "turn": 30}, "pilea"]
```

`x` 从左到右约 1 到 8，`height` 是摆好后的高度，花盆约 1.3，`turn` 是转多少度。模型要自己做的，或者许可证允许使用的。

**正文配图**：每件东西单独拍一张，三张一排。配置见 [fig.json](../examples/jiaojiao/fig.json) 和 [today.json](../examples/jiaojiao/today.json)。

## 掌机 `device`

<a href="../examples/pocket-mine/README.md"><img src="../examples/pocket-mine/hero.jpg" width="100%" alt="掌机样例：口袋矿工"></a>

一台灰白色掌机浮在桌面上，屏幕里是你的作品。全画面只有屏幕最鲜艳。

**适合**游戏、玩具、教学，有画面可以展示的项目。要 Blender。样例的配置：[pocket-mine/hero.json](../examples/pocket-mine/hero.json)

| 字段 | 作用 |
|:--|:--|
| `screen` | 屏幕里的截图，按 5:3 居中裁切 |
| `pixel` | 像素画填 `true`，放大后边缘保持清楚 |
| `background`、`body`、`accent` | 背景、机身、红色按键的颜色 |

**正文配图**：开发过程截三张，并排放；素材和调色板平铺成一张。源码见 [steps.html](../examples/_src/steps.html) 和 [tiles.html](../examples/_src/tiles.html)。

## 红笔批改 `paper`

<a href="../examples/grumble/README.md"><img src="../examples/grumble/hero.jpg" width="100%" alt="红笔批改样例：Grumble"></a>

一张摊在桌上的纸，印刷字整齐，红笔随手。红色只给批语。

**适合**检查、写作、测试，态度鲜明的工具。要 Blender。样例的配置：[grumble/hero.json](../examples/grumble/hero.json)

| 字段 | 作用 |
|:--|:--|
| `lines` | 最多五行。每行有 `text`，可加 `id`、`mark`、`note` |
| `mark` | `circle` 圈、`underline` 双线、`strike` 划掉、`cross` 打叉、`tick` 打勾 |
| `score` | 右上角的手写分数，不要就填 `null` |
| `pen`、`desk` | 笔和桌面的颜色 |

内容要真实，像你的用户会写出来的东西。中文行控制在 14 个字以内，英文 26 个字符以内。

**正文配图**：`"shot": "notes"` 拍三张纸条，`"shot": "detail"` 拍一张近景。配置见 [moods.json](../examples/grumble/moods.json) 和 [pass.json](../examples/grumble/pass.json)。

## 线刻版画 `lines`

<a href="../examples/tide/README.md"><img src="../examples/tide/hero.svg" width="100%" alt="线刻版画样例：潮汐"></a>

只用平行线画出一片海，被菜单栏上的图标吸起一座浪尖。

**适合**声音、天气、阅读、冥想。只要浏览器。样例的配置：[tide/hero.json](../examples/tide/hero.json)

| 字段 | 作用 |
|:--|:--|
| `peak` | 浪尖的左右位置，0 到 1，不要压到名字 |
| `image` | 放自己的图，整张刻成线，代替浪尖。剪影、图标、黑底照片最好，越亮的地方线越粗 |
| `invert` | 图是白底时填 `true` |
| `box` | 图放在哪：`[中心左右, 中心高低, 最宽, 最高]`，都是 0 到 1 |
| `ink`、`paper` | 底色，和线条最亮处的颜色 |
| `mid`、`deep` | 线条往下过渡的两个颜色 |
| `bar` | 不是桌面软件就填 `false`，去掉顶上的菜单栏 |
| `icon` | 画在菜单栏里的小图标，`bar` 关掉就没有了。填一段 SVG `path` 的 `d`；画布不是 24 时再填 `iconBox` |
| `clock` | 菜单栏右边的时间 |

名字是两到四个汉字时自动竖排，其他横排。要自己定，写 `"title": {"vertical": false}`。

**正文配图**：每个选项画一种线条纹样，叠起来就是组合。源码见 [sounds.html](../examples/_src/sounds.html) 和 [mix.html](../examples/_src/mix.html)。

## 数据海报 `data`

<a href="../examples/comma/README.md"><img src="../examples/comma/hero.jpg" width="100%" alt="数据海报样例：Comma"></a>

真实数据铺满画面，中间显出一个巨大的符号。

**适合**命令行、数据、只做一件事的工具。只要浏览器。样例的配置：[comma/hero.json](../examples/comma/hero.json)

| 字段 | 作用 |
|:--|:--|
| `source` | 一个文本文件，用前 400 行。先去掉姓名、账号和密钥 |
| `symbol` | 一两个字符，或一段画在 1600 × 800 里的 SVG `path`。`=`、`-` 这类扁的符号会显小，用 `path` 画 |
| `mark` | 数据里要染成主色的那个字符，比如逗号 |
| `accent`、`paper`、`dim` | 符号、底色、数据的颜色 |

**正文配图**：表格里只有出错的那一行用主色；按键用和标题一样的大字排成一行。源码见 [table.html](../examples/_src/table.html) 和 [keys.html](../examples/_src/keys.html)。

## 实体模型 `model`

<a href="../examples/beamline/README.md"><img src="../examples/beamline/hero.jpg" width="100%" alt="实体模型样例：Beamline"></a>

桌上的一座结构模型，深色细杆，黄铜节点，只有出问题的一处是红的。

**适合**计算库、硬件、建筑、网络结构。要 Blender。样例的配置：[beamline/hero.json](../examples/beamline/hero.json)

| 字段 | 作用 |
|:--|:--|
| `nodes` | 节点坐标 `[x, y, z]`，`z` 朝上，单位随意，会自动缩放 |
| `bars` | 每根杆连接哪两个节点，编号从 0 开始 |
| `red` | 标红的杆，填它在 `bars` 里排第几，从 0 开始 |
| `bar`、`joint`、`accent`、`background` | 杆、节点、标红处、背景的颜色 |

`nodes` 留空就是样例里的拱桥。树、网络、分子、机架，凡是由点和线组成的都能摆：

```json
"nodes": [[0,0,0], [4,0,0], [2,0,3]],
"bars": [[0,1], [1,2], [2,0]],
"red": [1]
```

**正文配图**：示意图沿用杆和红色，数字要真的算过。源码见 [forces.html](../examples/_src/forces.html)。

## 夜色玻璃 `glass`

<a href="../examples/yehang/README.md"><img src="../examples/yehang/hero.jpg" width="100%" alt="夜色玻璃样例：夜航"></a>

深蓝夜色里一张磨砂卡片，发光的刻度就是读数。光只落在数据上。

**适合**桌面小组件、监控、仪表盘、额度和进度。只要浏览器。样例的配置：[yehang/hero.json](../examples/yehang/hero.json)

| 字段 | 作用 |
|:--|:--|
| `dials` | 一到四个表盘。`value` 是 0 到 100 的进度；`show`、`unit` 换掉中间的字；`label`、`note` 写在下面；`color` 是光的颜色 |
| `background`、`glow` | 底色，和左右两团光的颜色 |

读数用真实的，或在图下写明是示例。已有真实界面时，直接放界面截图更好。

**正文配图**：`"shot": "panel"` 只留卡片，适合展开一项讲细节。章节条的圆环会跟着进度往前走。配置见 [panel.json](../examples/yehang/panel.json)、[section-1.json](../examples/yehang/section-1.json)。

## 线路图 `transit`

<a href="../examples/huancheng/README.md"><img src="../examples/huancheng/hero.svg" width="100%" alt="线路图样例：换乘"></a>

一张地铁图，站名就是步骤，交叉的地方就是共用的步骤。

**适合**流水线、流程、任务编排、路线图。只要浏览器。样例的配置：[huancheng/hero.json](../examples/huancheng/hero.json)

| 字段 | 作用 |
|:--|:--|
| `lines` | 每条线一个颜色和一串格点，只能走横、竖和 45 度 |
| `stops` | 车站：`stop` 填颜色，变成出事的站；`note` 是站上方的提示；`at` 位置，`label` 站名，`side` 站名放哪边，`big` 换乘站，圈更大、字更粗 |
| `unit`、`origin` | 一格多少像素，从哪里开始数 |
| `width`、`labelSize` | 线宽和站名字号，头图的站名不小于 44 |
| `trains` | 列车每秒走多少像素，只在存成 `.svg` 时会动，0 是不要列车 |

`side` 可以写 `up`、`down`、`left`、`right`、`ne`、`nw`、`se`、`sw`。出图后检查站名有没有压线。左上角留给名字。

**正文配图**：截一条线放大，讲一件事。配置见 [retry.json](../examples/huancheng/retry.json)。

## 邮票 `stamps`

<a href="../examples/yizhan/README.md"><img src="../examples/yizhan/hero.jpg" width="100%" alt="邮票样例：驿站"></a>

一版带齿孔的邮票，细线刻画，盖着邮戳。

**适合**通知、邮件、收藏、有多种类型的东西。只要浏览器。样例的配置：[yizhan/hero.json](../examples/yizhan/hero.json)

| 字段 | 作用 |
|:--|:--|
| `art`、`value`、`color` | 大票的画、面值、颜色 |
| `stamps` | 最多六枚小票，每枚有 `art`、`label`、`value`、`color` |
| `art` 可选 | `bird` `sun` `moon` `hill` `sea` `letter` `house` `bell` `leaf` `mail` `phone` `key` `terminal` |
| `postmark`、`postRing` | 邮戳中间的字和外圈的字，外圈用英文 |

**正文配图**：`"shot": "row"` 只排一行小票，拿来讲几个选项。配置见 [quiet.json](../examples/yizhan/quiet.json)。再加 `"flow": true`，邮票之间会用邮戳的波浪线连成流程，见 [route.json](../examples/yizhan/route.json)。

## 唱片 `record`

<a href="../examples/manzhuan/README.md"><img src="../examples/manzhuan/hero.svg" width="100%" alt="唱片样例：慢转"></a>

一张慢慢转着的黑胶。每首歌占的圈宽，就是它的长短。

**适合**音乐、播客、录音，或任何有先后、有长短的东西。只要浏览器，存成 `.svg` 会转。样例的配置：[manzhuan/hero.json](../examples/manzhuan/hero.json)

| 字段 | 作用 |
|:--|:--|
| `tracks` | 从外圈到里圈，每段的长短，单位随意。三到八段最好看 |
| `side` | 盘心下半的小字 |
| `background`、`ink` | 底色和字的颜色，名字也跟着变 |
| `label`、`label2` | 盘心上下两半的颜色 |
| `disc` | `[圆心横, 圆心竖, 半径]` |
| `arm` | `false` 不画唱臂 |
| `names`、`list` | 右边的曲目表：一串 `["名字", "时长"]`，和 `tracks` 一一对应；`list` 是文字的横坐标 |
| `now`、`playing` | 正在放第几首（从 0 数），和那一圈的颜色 |

**正文配图**：把唱片移到左下角，右边列出每一段的名字和长短。配置见 [end.json](../examples/manzhuan/end.json)。

## 星图 `stars`

<a href="../examples/lianxing/README.md"><img src="../examples/lianxing/hero.svg" width="100%" alt="星图样例：连星"></a>

夜空里的几颗星连成你的星座。

**适合**笔记、知识库、关系图、插件生态。只要浏览器，存成 `.svg` 会闪。样例的配置：[lianxing/hero.json](../examples/lianxing/hero.json)

| 字段 | 作用 |
|:--|:--|
| `stars` | 每颗星：`at` 位置，按 1600 × 800 算；`size` 大小，超过 9 就是四角星；`label` 名字；`side` 名字放 `up`、`down`、`left`、`right` |
| `links` | 哪两颗连线，写星的编号，从 0 开始 |
| `sky`、`star`、`accent`、`grid` | 天空、星、连线、经纬线的颜色 |
| `dust` | 背景星点的数量 |
| `focus` | 点亮第几颗星（从 0 数），没和它连着的都变暗 |
| `view` | `[看哪里横, 看哪里竖, 放大几倍]` |

六到十颗最好看，名字只写最重要的四五颗。连线要真有关系，线别从名字上穿过。左上角留给名字。

**正文配图**：用 `view` 放大一块，再用 `focus` 点亮要讲的那颗。配置见 [close.json](../examples/lianxing/close.json)。

## 远山 `hills`

<a href="../examples/wangui/README.md"><img src="../examples/wangui/hero.svg" width="100%" alt="远山样例：晚归"></a>

一层层淡下去的山，一个太阳。换几个颜色，就是清晨、正午或深夜。

**适合**天气、出行、阅读、日记，拿不准时也可以选它。只要浏览器，存成 `.svg` 时云会飘、鸟会飞。样例的配置：[wangui/hero.json](../examples/wangui/hero.json)

| 字段 | 作用 |
|:--|:--|
| `sky` | 天空从上到下的两个颜色 |
| `sun`、`sunColor` | `[横, 竖, 半径]` 和颜色，画成月亮也行 |
| `far`、`near` | 最远和最近那层山的颜色，中间自动过渡 |
| `layers` | 几层山，四到七层 |
| `trees` | `false` 不要松树 |
| `birds`、`clouds` | 鸟群位置 `[横, 竖]`，写 `null` 就没有；云是一串 `[横, 竖, 长]` |
| `seed` | 换个数字，换一片山 |

`far` 要和天空底部接近，才有空气感；`near` 用最深的颜色。

**正文配图**：同一片山换三种天色，并排放。配置见 [noon.json](../examples/wangui/noon.json)、[dusk.json](../examples/wangui/dusk.json)、[night.json](../examples/wangui/night.json)。

## 蓝图 `blueprint`

<a href="../examples/sunmao/README.md"><img src="../examples/sunmao/hero.svg" width="100%" alt="蓝图样例：榫卯"></a>

一张工程图纸，浅色线条画出你的东西，旁边标着尺寸。

**适合**硬件、三维打印、建筑、生成器，或任何有线条图标的项目。只要浏览器，存成 `.svg` 时有一段亮线沿着其中一条轮廓走。样例的配置：[sunmao/hero.json](../examples/sunmao/hero.json)

| 字段 | 作用 |
|:--|:--|
| `drawing` | 一串 SVG path，按 1600 × 800 的坐标写，后面的盖住前面的。也可以写 `{"path": "…", "solid": true, "width": 2}`：`solid` 挡住后面的线，`accent` 用重点色，`fill` 填颜色，`dash` 虚线（只在 `.svg` 里有） |
| `dims` | 尺寸线：`[起点横, 起点竖, 终点横, 终点竖, "文字"]`。末尾再加一个 `true`，就是单箭头的标注：箭头在起点，字在终点 |
| `labelSize` | 尺寸的字号，默认 54 |
| `paper`、`ink`、`accent` | 图纸、线条、尺寸的颜色 |
| `view` | `[看哪里横, 看哪里竖, 放大几倍]` |
| `trace` | `false` 不要那段会走的亮线。亮线默认走 `drawing` 的最后一项，想让它走别的，就在那一项里写 `"trace": true` |

已经有图标时，把图标 `.svg` 里的 `d="…"` 抄进来，用 `view` 放大。画得越少越清楚，尺寸最多标三处，数字要是真的。

**正文配图**：用 `view` 放大一个细节。配置见 [close.json](../examples/sunmao/close.json)，盒子是 [box.py](../examples/_src/box.py) 算出来的。

## 套色印刷 `riso`

<a href="../examples/dieyin/README.md"><img src="../examples/dieyin/hero.jpg" width="100%" alt="套色印刷样例：叠印"></a>

三种油墨叠出几何形，带着网点、颗粒和一点没对准。

**适合**设计、配色、印刷、创意工具。只要浏览器。样例的配置：[dieyin/hero.json](../examples/dieyin/hero.json)

| 字段 | 作用 |
|:--|:--|
| `inks` | 三个油墨颜色，叠起来要还能看 |
| `paper` | 纸色 |
| `seed` | 换一个数字，颗粒就不一样 |

名字的颜色在 `title.color`，跟三种油墨里最深的一种走。

**正文配图**：同一个图形换三套油墨，三张一排；`"shot": "swatch"` 列出叠成的七种颜色。配置见 [morning.json](../examples/dieyin/morning.json)。

## 剪纸地形 `contour`

<a href="../examples/depths/README.md"><img src="../examples/depths/hero.jpg" width="100%" alt="剪纸地形样例：深浅"></a>

九层纸一层层剪下去，像俯看一片湖底。

**适合**地图、户外、水文，讲深浅、高低、层级的项目。要 Blender。样例的配置：[depths/hero.json](../examples/depths/hero.json)

| 字段 | 作用 |
|:--|:--|
| `colors` | 从最上层到最下层的颜色，几个颜色就是几层 |
| `seed` | 换一个数字，换一片地形 |
| `route` | 一条虚线路线，写几个 `[x, y]`，x 约 -8 到 8，y 约 -4 到 4 |
| `accent` | 路线的颜色 |

**正文配图**：`"shot": "close"` 拍近景。配置见 [close.json](../examples/depths/close.json)。

## 毛线 `knit`

<a href="../examples/stitch/README.md"><img src="../examples/stitch/hero.jpg" width="100%" alt="毛线样例：Stitch"></a>

名字和花边都是一针一针织出来的，每一针有三股毛线。

**适合**拼接、合并、节日、温暖的小工具。要 Blender。样例的配置：[stitch/hero.json](../examples/stitch/hero.json)

| 字段 | 作用 |
|:--|:--|
| `colors` | 几种毛线的颜色，编号从 0 开始，0 是底色 |
| `nameColor` | 名字用几号毛线 |
| `motif` | 上下花边，几行一样长的字符，数字是颜色编号，点是底色 |
| `grid` | 横竖各多少针，宽高比要和 `size` 差不多 |

名字六个字母左右最好看，太长会缩得很小。

**正文配图**：换一组底色，把关键的一句算式或数字织出来。配置见 [sum.json](../examples/stitch/sum.json)。

## 书架 `shelf`

<a href="../examples/sql-nights/README.md"><img src="../examples/sql-nights/hero.jpg" width="100%" alt="书架样例：七夜"></a>

木架上一排书，第一本是项目名，后面每本是一章。

**适合**教程、文档、课程、资料合集。要 Blender。样例的配置：[sql-nights/hero.json](../examples/sql-nights/hero.json)

| 字段 | 作用 |
|:--|:--|
| `books` | 每章一本，最多 12 本。写标题就行，也可以写 `{"title": "分组数数", "note": "3", "out": 1.1}`。还能加 `color`、`w`（厚，约 0.8 到 1.2）和 `h`（高，约 5.7 到 7.1），不写就高矮随机 |
| `out` | 抽出来多少，0 到 2。超过 1.8 会挡住右边那本 |
| `color`、`ink` | 大书的颜色和字的颜色 |
| `shelf`、`wall` | 木架和墙的颜色 |

中文标题 5 个字以内最清楚。灯光会让颜色变艳，填灰一点的。七八本时每本够宽，字好认。

**正文配图**：讲到哪一章，就把那一本抽出来，用 `"shot": "close"` 拍。配置见 [close.json](../examples/sql-nights/close.json)。

## 活字 `type`

<a href="../examples/huozi/README.md"><img src="../examples/huozi/hero.jpg" width="100%" alt="活字样例：活字"></a>

一整盘铅字，名字是嵌在中间的两枚黄铜大字。

**适合**字体、排版、写作、输入法。要 Blender。样例的配置：[huozi/hero.json](../examples/huozi/hero.json)

| 字段 | 作用 |
|:--|:--|
| `name` | 最多 7 个字或字母，两三个最好。5 个起会自动缩小一号 |
| `text` | 小字的内容，用和项目有关的一段话 |
| `fontfile` | 字体文件，留空就用系统宋体 |
| `metal`、`accent`、`nameInk` | 铅字、大字底座、大字字面的颜色 |

字体要允许用在图片里。`accent` 是金属色，出来会比填的更艳，挑灰一点的。

**正文配图**：`"shot": "close"` 拍近景。配置见 [close.json](../examples/huozi/close.json)。

## 章节条和下载按钮

<img src="../examples/yehang/section-1.svg" width="100%" alt="夜色玻璃的章节条：1 装上它">

<img src="../examples/huancheng/section-2.svg" width="100%" alt="线路图的章节条：断了，从断的地方接">

<img src="../examples/dieyin/section-1.svg" width="100%" alt="套色印刷的章节条：挑三种油墨">

<img src="../examples/yehang/button-mac.svg" width="270" alt="下载 macOS 版">

每种风格都有自己的配色和花纹。

| 字段 | 作用 |
|:--|:--|
| `shot` | `section` 章节条，`button` 按钮 |
| `text`、`note` | 主要的字；按钮下面那行小字 |
| `step` | `[第几节, 一共几节]`，圆环和线路会跟着走 |
| `kit` | 换颜色：`background`、`ink`、`accent`、`button` |

导出成 `.svg`，字是矢量的，放多大都清楚，圆角外面是透明的。也可以存成 `.png`。按钮在 README 里放 270 宽。

## 自己画一张

都不合适时，写一个 HTML，再导出成图：

```bash
python3 <技能目录>/scripts/render.py hero.html hero.png 1600 800
```

- 先写下三样东西：一个主角，三到四个颜色，一种说话的语气。
- 名字的字号在 110px 以上，其他必须读的字不小于 54px，手机上才看得清。装饰用的小字不算。
- 每种风格换一种标题字。圆体温和，宋体安静，粗衬线有脾气，细黑体精确。
- 中英文混排时调到一样粗，同一字重在两种字体里往往不一样。
- 连用的标点用半角，“？！”用全角会空出一大截。
- 细线至少 3px，不然在手机上会糊成一片。
- 不用渐变球、光斑和图库素材凑数。

## 换台电脑，字会不会变

配置里的字体依次往后找，macOS 上和样例一致；Windows 和 Linux 会用系统里相近的字体，出图后看一眼。导出成 JPG 或 PNG 以后就固定了，读者看到的都一样。
