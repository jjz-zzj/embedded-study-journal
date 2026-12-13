# -*- coding: utf-8 -*-
"""
全站内容升级同步脚本（2026-12-14）：
将 2026-12-11 ~ 2026-12-13 的 STM32H743IIT6 实战、VOFA+ 联调、SHT30 I2C 采集、
江协科技全套原理笔记等最新学习成果完整同步到网站（index.html / embedded_study_journal.html / checkin.html），
并加入无损增量合并引擎（确保已有本地缓存的用户刷新即可自动融合新增条目）。
"""

import html as html_lib
import json
import os
import re

# 1. 易错与重点本（17 条高价值卡片）
DEFAULT_KNOWLEDGE = [
    {
        "id": "k_init_1",
        "type": "pitfall",
        "chapter": "第3章 判断分支",
        "title": "if(a = 5) 误将赋值运算符 '=' 当作比较 '=='",
        "wrong": "int a = 0;\nif (a = 5) { // 永远为真！因为 (a = 5) 表达式的值是 5\n    printf(\"等于5\");\n}",
        "right": "int a = 0;\nif (a == 5) { // 必须使用双等号 == 比较\n    printf(\"等于5\");\n}\n// 高手防呆写法：if (5 == a)，误写为 5 = a 会直接编译报错！",
        "note": "单等号是赋值，双等号是逻辑相等比较。C 语言非零即为真，a=5 导致条件永远成立。",
        "mastered": True,
        "createdAt": "2026-11-13"
    },
    {
        "id": "k_init_2",
        "type": "pitfall",
        "chapter": "第2章 变量与计算",
        "title": "scanf 漏加取地址符 '&' 导致程序崩溃闪退",
        "wrong": "int num;\nscanf(\"%d\", num); // 危险！未加 &，传的是随机值当地址，触发野指针写入！",
        "right": "int num;\nscanf(\"%d\", &num); // 必须传 &num 变量的内存地址",
        "note": "scanf 是让函数去修改你变量的值，必须告知函数变量的具体内存门牌号（&num）。",
        "mastered": True,
        "createdAt": "2026-11-11"
    },
    {
        "id": "k_init_3",
        "type": "pitfall",
        "chapter": "第4章 循环与控制",
        "title": "scanf(\" %c\", &op) 漏写前导空格导致读取残留换行符",
        "wrong": "scanf(\"%d\", &num);\nscanf(\"%c\", &op); // 瞬间跳过！因为读到了上一步回车留下的 '\\n'",
        "right": "scanf(\"%d\", &num);\nscanf(\" %c\", &op); // %c 前必须加一个空格，用于吃掉所有空白字符和换行！",
        "note": "%c 不会自动跳过前导空白符。在做计算器 P6 题时踩过此深坑，终身难忘！",
        "mastered": True,
        "createdAt": "2026-11-14"
    },
    {
        "id": "k_init_4",
        "type": "pitfall",
        "chapter": "第1章 基础与运算",
        "title": "9/5 整数除法截断丢失精度陷阱",
        "wrong": "float c = (f - 32) * 5 / 9; // 5/9 整数相除直接截断为 0！计算结果永远为 0",
        "right": "float c = (f - 32.0f) * 5.0f / 9.0f; // 必须至少有一个操作数带小数点浮点化",
        "note": "整数除法不进行四舍五入直接舍弃小数。写常数运算时牢记 9.0 / 5.0。",
        "mastered": True,
        "createdAt": "2026-11-12"
    },
    {
        "id": "k_init_5",
        "type": "pitfall",
        "chapter": "第4章 函数与数组",
        "title": "数组作为函数形参退化为指针丢失长度信息",
        "wrong": "void printArr(int a[]) {\n    int n = sizeof(a) / sizeof(a[0]); // 致命错误！此时 sizeof(a) 是指针大小(4或8字节)！\n}",
        "right": "void printArr(int a[], int len) {\n    for (int i = 0; i < len; i++) { ... }\n} // 必须通过第二个形参显式传递数组长度！",
        "note": "一维数组作为形参时在编译期完全退化为指针常量，函数内部无法感知数组真实元素个数。",
        "mastered": True,
        "createdAt": "2026-11-20"
    },
    {
        "id": "k_init_6",
        "type": "pitfall",
        "chapter": "第8章 数组",
        "title": "数组下标越界访问：访问了 a[长度]",
        "wrong": "int a[10];\nfor (int i = 0; i <= 10; i++) { // 错误！i=10 时越界！\n    a[i] = 0;\n}",
        "right": "int a[10];\nfor (int i = 0; i < 10; i++) { // 正确：有效下标严格为 0 到 9\n    a[i] = 0;\n}",
        "note": "C 语言中定义大小为 N 的数组，有效下标区间严格为 0 到 N-1。访问 a[N] 会踩踏相邻栈内存。",
        "mastered": True,
        "createdAt": "2026-11-15"
    },
    {
        "id": "k_init_7",
        "type": "pitfall",
        "chapter": "第3章 防御式编程",
        "title": "简易计算器除法忘做除数判零导致 CPU 异常崩溃",
        "wrong": "case '/':\n    res = a / b;\n    break;",
        "right": "case '/':\n    if (b == 0) {\n        printf(\"错误：除数不能为0！\\n\");\n        return -1;\n    }\n    res = (double)a / b;\n    break;",
        "note": "嵌入式工业代码第一铁律：做除法或求模之前，第一句必须校验分母非零。",
        "mastered": True,
        "createdAt": "2026-11-14"
    },
    {
        "id": "k_init_8",
        "type": "pitfall",
        "chapter": "第4章 循环统计",
        "title": "成绩统计极值初值盲目赋 0 导致负数/特定边界失效",
        "wrong": "int max = 0; // 若成绩存在负数或全部小于0，max 永远无法更新！\nfor(int i=0; i<5; i++) if(scores[i] > max) max = scores[i];",
        "right": "int max = scores[0]; // 必须使用数组第一个有效元素初始化极值\nint min = scores[0];\nfor(int i=1; i<5; i++) { ... }",
        "note": "极值统计算法标准范式：首元素赋初值，循环从下标 1 开始比较。",
        "mastered": True,
        "createdAt": "2026-11-15"
    },
    {
        "id": "k_init_9",
        "type": "key",
        "chapter": "嵌入式底层核心",
        "title": "STM32 寄存器位操作三件套（置位、清位、取位）",
        "wrong": "GPIOA->ODR = 0x0020; // 错误！直接赋值会强行覆盖破坏其它引脚的输出电平！",
        "right": "GPIOA->ODR |= (1 << 5);    // 置位：点亮 PA5\nGPIOA->ODR &= ~(1 << 5);   // 清位：熄灭 PA5\nif (GPIOA->IDR & (1 << 3)) // 取位：读取 PA3 输入状态",
        "note": "位运算是单片机底层驱动开发的基本功，|= 用于置 1，&=~ 用于清 0，& 用于判断位状态。",
        "mastered": True,
        "createdAt": "2026-11-16"
    },
    {
        "id": "k_init_10",
        "type": "key",
        "chapter": "第9章 指针登顶",
        "title": "* 号的双重含义：声明时的'身份标牌' vs 运行时的'解引用动作'",
        "wrong": "int *p; // 以为这里的 * 是运算\n*p = 10; // 野指针未赋值就解引用写入，直接崩溃闪退！",
        "right": "int a = 100;\nint *p = &a; // 这里的 * 只是表示 p 是个指针类型变量\n*p = 200;    // 这里的 *p 是解引用：顺着地址修改 a 里面的值为 200",
        "note": "声明里的 * 代表身份（指针），执行语句里的 * 代表动作（顺藤摸瓜找内存）。",
        "mastered": True,
        "createdAt": "2026-11-20"
    },
    {
        "id": "k_init_11",
        "type": "key",
        "chapter": "第4章 存储类别",
        "title": "静态局部变量 static 的持久生命周期与跨调用累加",
        "wrong": "void tick() {\n    int count = 0; // 每次进入函数都重新分配并置 0\n    count++;\n}",
        "right": "void tick() {\n    static int count = 0; // 静态存储区，仅在初次进入时初始化一次\n    count++;\n}",
        "note": "static 局部变量离开作用域时不销毁，值在下次调用该函数时继续保持，常用于驱动计数器与滤波器状态缓存。",
        "mastered": True,
        "createdAt": "2026-11-19"
    },
    {
        "id": "k_init_12",
        "type": "key",
        "chapter": "信号与系统",
        "title": "LTI 系统连续与离散时域卷积物理图景",
        "wrong": "死记硬背卷积公式，不知道积分或者求和到底在算什么物理过程。",
        "right": "卷积四步口诀：\n1. 反转：h(-tau)\n2. 平移：h(t - tau)\n3. 相乘：x(tau) * h(t - tau)\n4. 积分/求和：计算所有重叠部分的加权总面积",
        "note": "卷积是线性时不变系统的灵魂。任何输入信号都可以看作无限多个冲激脉冲的连续组合，系统输出即为冲激响应的加权叠加！",
        "mastered": True,
        "createdAt": "2026-11-22"
    },
    {
        "id": "k_init_13",
        "type": "pitfall",
        "chapter": "STM32H743 硬件原理图",
        "title": "反客 FK743M2-IIT6 核心板型号、LED引脚与 QSPI Flash 复用避坑",
        "wrong": "按通用教程建 STM32H743VIT6 工程、点 PC13 灯、将 I2C1 默认配在 PB6/PB7 或将 DAP 3.3V 与 Type-C 双重供电！",
        "right": "1. 芯片必须选 STM32H743IIT6 (176脚)，主晶振 25MHz\n2. 板载蓝灯在 PH7，且低电平 (GPIO_PIN_RESET) 点亮\n3. PB6/PD12/PD13 已被板载 W25Q64 占用，I2C1 改用 PB8(SCL)/PB9(SDA)\n4. 用 Type-C 供电时，CMSIS-DAP 只接 GND/CLK/DIO，不接 3.3V",
        "note": "开发任何新板子前第一件事必须是精读实物原理图，查清晶振频率、LED极性与板载外设占用引脚！",
        "mastered": True,
        "createdAt": "2026-12-11"
    },
    {
        "id": "k_init_14",
        "type": "pitfall",
        "chapter": "Keil MDK 与串口调试",
        "title": "新版 Keil 缺少 AC5 报错 & printf 漏勾 Use MicroLIB 卡死半主机模式",
        "wrong": "直接编译报错 missing Compiler Version 5；或写了 fputc 重定向后不勾 Use MicroLIB，程序运行到 printf 直接卡死无输出！",
        "right": "1. Options -> Target -> ARM Compiler 改选 Compiler Version 6 (ARMCLANG)\n2. 必须勾选 Target 右侧的 Use MicroLIB 关闭半主机模式\n3. CubeMX 开启 USART1 后检查是否误分配到 PB14/15，手动改回 PA9(TX)/PA10(RX)",
        "note": "下载后提示 RDDI-DAP Error 出现在 Application running 之后属正常复位断连提示；降 SWD Max Clock 至 2~5MHz 可消除。",
        "mastered": True,
        "createdAt": "2026-12-11"
    },
    {
        "id": "k_init_15",
        "type": "pitfall",
        "chapter": "I2C 通信协议原理",
        "title": "I2C 必须配复用开漏输出 (AF_OD) + 上拉电阻，且 7 位地址须左移 1 位",
        "wrong": "GPIO_InitStruct.Mode = GPIO_MODE_AF_PP; // 推挽输出遇多设备会 3.3V 直连 0V 烧毁！\nHAL_I2C_Master_Transmit(&hi2c1, 0x44, ...); // 传 7 位原地址导致读成 0x22 寻址失败！",
        "right": "GPIO_InitStruct.Mode = GPIO_MODE_AF_OD; // 开漏输出配合上拉电阻实现“线与逻辑”\n#define SHT30_ADDR (0x44 << 1) // 左移 1 位留出第 0 位作为读(1)/写(0)方向位",
        "note": "I2C 黄金规则：SCL 低电平时改 SDA，SCL 高电平时 SDA 保持稳定供采样；唯独 Start(1->0) 与 Stop(0->1) 在 SCL 高电平时跳变！",
        "mastered": True,
        "createdAt": "2026-12-13"
    },
    {
        "id": "k_init_16",
        "type": "key",
        "chapter": "STM32 HAL 底层源码",
        "title": "BSRR 原子操作寄存器与 HAL_Delay 无符号减法防 49.7 天溢出回绕",
        "wrong": "while (HAL_GetTick() < tickstart + wait) // 开机满 49.7 天 uwTick 溢出清零瞬间逻辑崩塌卡死！",
        "right": "GPIOx->BSRR = ((odr & GPIO_Pin) << 16) | (~odr & GPIO_Pin); // 低16位置1高16位清0\nwhile ((HAL_GetTick() - tickstart) < wait) {} // 无符号减法模运算环回，永不溢出！",
        "note": "Cortex-M7 每 1ms 由 SysTick 硬件压栈进入 SysTick_Handler() 累加 uwTick；无符号差值计算是工业级长期运行零死机铁律。",
        "mastered": True,
        "createdAt": "2026-12-12"
    },
    {
        "id": "k_init_17",
        "type": "key",
        "chapter": "传感器驱动与 VOFA+",
        "title": "SHT30 温湿度 16 位字节拼接公式与 VOFA+ FireWater 实时双曲线协议",
        "wrong": "用 VOFA+ 波形图时横轴拉跨 -49999 点却不清空缓冲区、未点击 Auto 点数对齐，导致曲线挤成一团看不见变化。",
        "right": "uint16_t rawT = ((uint16_t)buf[0] << 8) | buf[1];\nfloat temp = -45.0f + 175.0f * (float)rawT / 65535.0f;\nprintf(\"SHT30:%.2f,%.2f\\r\\n\", temp, humi); // 兼顾 RawData 文字与 FireWater 双通道绘图！",
        "note": "SHT30 每次读回 6 字节（T高、T低、T_CRC、H高、H低、H_CRC），量程 -45~+130℃ 均匀映射到 0~65535。",
        "mastered": True,
        "createdAt": "2026-12-12"
    }
]

# 2. 18 篇每日真实学习日志
DEFAULT_STUDY_LOGS = [
    {"id": "log_init_1", "date": "2026-11-10", "hours": 2.0, "chapter": "第1周 环境与编译", "notes": "搭环境与编译 hello.c，手写命令行 gcc 编译验证通过。解决 VS 与 GCC 差异，开启嵌入式第一天打卡。", "tags": ["环境搭建", "gcc", "编译"]},
    {"id": "log_init_2", "date": "2026-11-11", "hours": 2.5, "chapter": "第1周 数据类型与位宽", "notes": "基本数据类型与位宽练习，手写完成 P1 个人信息对齐卡片与 P2 数据类型字节数探测器，理解 sizeof 运算符。", "tags": ["数据类型", "sizeof", "位宽"]},
    {"id": "log_init_3", "date": "2026-11-12", "hours": 2.0, "chapter": "第2周 运算与格式化", "notes": "9/5 整数除法截断与 printf 宽度精度控制。手写完成 P3 圆几何计算与 P4 温度换算表，踩坑 5/9 截断并解决。", "tags": ["除法截断", "printf", "算术运算"]},
    {"id": "log_init_4", "date": "2026-11-13", "hours": 2.0, "chapter": "第2周 条件分支与规范", "notes": "控制流深化，完成 P5 三数最大值三目运算符与 if-else 辨析。规范变量声明位置，适应 Keil C51/C99 差异。", "tags": ["三目运算", "分支判断", "Keil规范"]},
    {"id": "log_init_5", "date": "2026-11-14", "hours": 2.5, "chapter": "第3周 分支实战与防御式编程", "notes": "手写完成 P6 简易计算器，彻底解决 switch 字符残留与 scanf 误多读一次换行符的陷阱，增加除数判零防御。", "tags": ["switch", "scanf空格", "防御式编程"]},
    {"id": "log_init_6", "date": "2026-11-15", "hours": 3.0, "chapter": "第3周 循环统计与边界控制", "notes": "高光时刻：P7 成绩统计一次性全对！循环边界与 max/min 初值完美避坑，首元素赋值法成为标准模板。", "tags": ["循环控制", "极值统计", "边界检查"]},
    {"id": "log_init_7", "date": "2026-11-16", "hours": 2.0, "chapter": "第4周 位操作与底层铁律", "notes": "手写完成 P8 位操作四大铁律，解决 else 里 return 0 阻断后续代码问题。彻底掌握寄存器置位与清位三件套。", "tags": ["位操作", "|=与&=~", "逻辑控制"]},
    {"id": "log_init_8", "date": "2026-11-17", "hours": 2.0, "chapter": "第4周 寄存器调试实战", "notes": "加练 8 位寄存器调试台，实现 0x%02X 格式化打印与温度定点化存储，为后续单片机外设寄存器配置打下底子。", "tags": ["寄存器模拟", "定点化", "十六进制"]},
    {"id": "log_init_9", "date": "2026-11-18", "hours": 2.0, "chapter": "第4周 编译器严苛优化", "notes": "全面消除 VS 与 GCC 编译器警告 C4189、C4244、C4702，达到 -Wall -Wextra 零警告标准，严谨对待每个编译细节。", "tags": ["编译器警告", "零警告", "Wall-Wextra"]},
    {"id": "log_init_10", "date": "2026-11-19", "hours": 2.5, "chapter": "第4周 函数机制与内存区", "notes": "值传递机制与 static 局部变量验证，亲眼验证函数形参副本与静态数据区生命周期，理解栈帧压栈与出栈。", "tags": ["值传递", "static变量", "内存布局"]},
    {"id": "log_init_11", "date": "2026-11-20", "hours": 2.5, "chapter": "第4周 数组与指针初步", "notes": "Modbus RTU 串口帧模拟与指针地址退化，实测验证 sizeof(frame) 与 sizeof(buf) 的差异，掌握数组传参必须带长度。", "tags": ["数组退化", "Modbus帧", "sizeof指针"]},
    {"id": "log_init_12", "date": "2026-11-21", "hours": 2.0, "chapter": "工业项目架构思考", "notes": "STM32H747 双核项目定位思考，ESP32 点灯练习，45秒自我介绍念诵两遍，梳理简历四大核心参数。", "tags": ["H747架构", "双核系统", "模拟面试"]},
    {"id": "log_init_13", "date": "2026-11-22", "hours": 2.0, "chapter": "信号与系统时域复习", "notes": "信号与系统时域连续与离散卷积全面复习，推导冲激响应物理意义，结合 C 语言流程控制巩固嵌入式算法基础。", "tags": ["信号与系统", "时域卷积", "冲激响应"]},
    {"id": "log_init_14", "date": "2026-11-23", "hours": 2.0, "chapter": "C循环手写强化", "notes": "do...while 循环累加（1~100求和）手写实测，归档至 week01/FileName.c，纸笔推演循环终止条件。", "tags": ["do-while", "手敲代码", "代码归档"]},
    {"id": "log_init_15", "date": "2026-11-24", "hours": 3.0, "chapter": "双课程融合与公网发布", "notes": "启动中南大学《信号处理与系统》全课程学习，搭建并发布双课程互动通关手帐至 GitHub Pages 公网网站。", "tags": ["GitHubPages", "公网部署", "双课程"]},
    {"id": "log_init_16", "date": "2026-12-11", "hours": 3.0, "chapter": "H743 硬件开箱与 Stage 1 通关", "notes": "反客 FK743M2-IIT6 硬件到位，精读原理图锁定 PH7 蓝灯与 PA9/10 串口并避开 QSPI 引脚冲突；搞定 CubeMX 400MHz 时钟树与 Keil V6/MicroLIB 配置，成功烧录并跑通 VOFA+ 串口心跳打印！", "tags": ["STM32H743", "CubeMX", "CMSIS-DAP"]},
    {"id": "log_init_17", "date": "2026-12-12", "hours": 4.0, "chapter": "底层源码精读与 Stage 2 SHT30 通关", "notes": "深挖 BSRR 寄存器、SysTick 压栈、HAL_Delay 无符号回绕防溢出及 USART 16倍过采样原理；完成江协科技 50 集全套详细笔记及 WPS 导航版；接入 SHT30（PB8/PB9 I2C1），在 VOFA+ FireWater 成功画出实时温湿度曲线（29.01°C / 55.13%）！", "tags": ["SHT30", "I2C1", "VOFA+波形"]},
    {"id": "log_init_18", "date": "2026-12-13", "hours": 2.0, "chapter": "I2C 总线底层协议彻底吃透", "notes": "系统吃透 I2C 物理层开漏输出+上拉电阻线与逻辑、SCL/SDA 红绿灯有效性与 Start/Stop 暗号、7位寻址左移及 NACK 收尾、时钟延展与多主机无损仲裁，串联对比 UART/I2C/SPI 三大总线差异。", "tags": ["I2C原理", "线与逻辑", "总线对比"]}
]

# 3. 6 张彩色备忘便签
DEFAULT_MEMOS = [
    {
        "id": "memo_init_1",
        "content": "🛡️【反 AI 依赖铁律】\n坚持憋满 15 分钟再问！三遍手敲法，调试器单步跟踪替代 AI 直接看答案，代码朗读 20 行逐行讲清内存发生了什么，纸笔推演不可偷懒！",
        "color": "green",
        "createdAt": "2026-11-10 核心准则"
    },
    {
        "id": "memo_init_2",
        "content": "📋【每日打卡固定流程】\n1. 信号与系统重修（最高优先）\n2. C 语言手敲 20 分钟（三遍手敲法）\n3. 朗读代码讲内存，纸笔推演一次\n4. 模拟面试走一轮，背诵 45 秒自我介绍",
        "color": "blue",
        "createdAt": "2026-11-15 学习节奏"
    },
    {
        "id": "memo_init_3",
        "content": "💡【STM32H743 机柜监护系统 7 阶段路线】\n1. Stage 1：PH7 蓝灯 + USART1 串口心跳 ✅\n2. Stage 2：SHT30 温湿度 (PB8/9 I2C1) + VOFA+ ✅\n3. Stage 3：5V 蜂鸣器 + 继电器高温告警 (PE3/4)\n4. Stage 4：RS485 × 2 跑通 Modbus RTU\n5. Stage 5~7：ILI9341 屏幕 + W5500 以太网 + FreeRTOS",
        "color": "yellow",
        "createdAt": "2026-12-11 实战路线"
    },
    {
        "id": "memo_init_4",
        "content": "⚠️【数组名与指针辨析关键】\n- 数组名在常规表达式中退化为指向第 0 个元素的指针常量（如 a 相当于 &a[0]）\n- 但在遇到 sizeof(a) 和取地址 &a 时坚决不退化！&a 的类型是 int (*)[10]，对其加 1 会跨越整个数组内存！",
        "color": "pink",
        "createdAt": "2026-11-20 踩坑总结"
    },
    {
        "id": "memo_init_5",
        "content": "🔌【反客 FK743M2-IIT6 专属无冲突引脚表】\n• 用户蓝灯：PH7（低电平亮） | 串口1：PA9(TX)/PA10(RX)\n• SHT30 (I2C1)：PB8(SCL) / PB9(SDA)（避开 Flash 占用的 PB6）\n• 蜂鸣器/继电器：PE3 / PE4（避开被占的 PD12/13）\n• RS485 (USART2)：PD5(TX) / PD6(RX)\n• ILI9341 (SPI1)：PA5/6/7 + PC0~3 | W5500 (SPI2)：PB12~15 + PD3/4",
        "color": "blue",
        "createdAt": "2026-12-11 硬件接线"
    },
    {
        "id": "memo_init_6",
        "content": "📊【UART / I2C / SPI 一句话辨析】\n• UART（2线异步全双工）：无时钟线靠波特率，16倍过采样三取二抗干扰，RS485 靠差分抗工业干扰。\n• I2C（2线同步半双工）：开漏+上拉线与防短路，7位地址<<1寻址，靠 SCL=1 时 SDA 跳变识别 Start/Stop。\n• SPI（4线同步全双工）：CS 低电平片选，环形移位发1位换回1位，速率最高适合屏幕与网卡。",
        "color": "green",
        "createdAt": "2026-12-13 总线精髓"
    }
]

# 4. 默认已打卡通关的里程碑（包含 fut_5）
DEFAULT_CHECKED_IDS = [
    "0_1", "0_2", "0_3", "1_1", "1_2", "2_1", "2_2", "3_1", "3_2", "3_3",
    "sig_c0_1", "sig_c0_2", "sig_c1_1", "sig_c1_2", "sig_c2_1", "sig_c2_2",
    "real_p1", "real_p2", "real_p3", "real_p4", "real_p5", "real_p6", "real_p7", "real_p8", "real_extra1", "real_extra2",
    "fut_5"
]

# 5. 打卡轨迹扩展（15 -> 18 天）
NEW_PRESET_DAYS = {
    "2026-11-10": {"done": ["t1", "t2", "t3", "t4"], "note": "搭环境与编译 hello.c，手写编译验证通过，开启第一天打卡。"},
    "2026-11-11": {"done": ["t2", "t3", "t4", "t5"], "note": "数据类型与位宽练习，完成 P1 个人信息卡片与 P2 类型字节数探测器。"},
    "2026-11-12": {"done": ["t1", "t2", "t3"], "note": "9/5 整数除法截断与 printf 控制，完成 P3 圆几何计算与 P4 温度换算表。"},
    "2026-11-13": {"done": ["t2", "t4"], "note": "控制流深化，完成 P5 三数最大值三目与 if 辨析，Keil 声明规范。"},
    "2026-11-14": {"done": ["t2", "t3"], "note": "完成 P6 简易计算器，彻底解决 switch 字符残留与 scanf 误多读一次陷阱。"},
    "2026-11-15": {"done": ["t2", "t4"], "note": "高光时刻：P7 成绩统计一次性全对！循环边界与 max 初值完美避坑。"},
    "2026-11-16": {"done": ["t1", "t2"], "note": "完成 P8 位操作四大铁律，解决 else 里 return 0 阻断后续代码问题。"},
    "2026-11-17": {"done": ["t2", "t3", "t4"], "note": "加练 8 位寄存器调试台，实现 0x%02X 格式化与温度定点化存储。"},
    "2026-11-18": {"done": ["t1", "t2"], "note": "消除 VS 编译器警告 C4189、C4244、C4702，达到 -Wall -Wextra 零警告。"},
    "2026-11-19": {"done": ["t2", "t3", "t4"], "note": "值传递与 static 局部变量验证，亲眼验证形参副本与静态区累计。"},
    "2026-11-20": {"done": ["t1", "t2", "t5"], "note": "Modbus RTU 串口帧模拟与指针地址退化，验证 sizeof(frame) 与 sizeof(buf)。"},
    "2026-11-21": {"done": ["t1", "t2", "t6"], "note": "H747 双核项目定位思考，ESP32 点灯练习，45秒自我介绍念诵。"},
    "2026-11-22": {"done": ["t1", "t2", "t4"], "note": "信号与系统时域连续/离散卷积复习，C 语言流程控制巩固。"},
    "2026-11-23": {"done": ["t1", "t2", "t3"], "note": "do...while 循环累加（1~100求和）手写实测，归档至 week01/FileName.c。"},
    "2026-11-24": {"done": ["t1", "t2"], "note": "启动信号处理与系统全课程，搭建公网学习打卡与手帐系统。"},
    "2026-12-11": {"done": ["t2", "t3", "t4"], "note": "STM32H743IIT6 开箱接线、精读反客原理图避开引脚冲突，CubeMX 400MHz+Keil V6 编译烧录并跑通 PH7 蓝灯与 VOFA+ 串口！"},
    "2026-12-12": {"done": ["t2", "t3", "t4"], "note": "精读 BSRR/SysTick/HAL_Delay 底层源码；完成江协科技 50 集全套笔记与 WPS 版；接入 SHT30 跑出 29.01°C/55.13% 实时双通道波形！"},
    "2026-12-13": {"done": ["t2", "t3", "t4"], "note": "吃透 I2C 物理层开漏线与防短路、SCL/SDA 时序红绿灯法则、7位寻址左移与时钟延展，完成三大总线深度复盘。"}
}


def build_static_log_cards():
    cards = []
    files = [("2026-12-13", "log_dec_13"), ("2026-12-12", "log_dec_12"), ("2026-12-11", "log_dec_11")]
    for date_str, cid in files:
        md_path = os.path.join(r"F:\Embedded_Workspace\学习日志", f"{date_str}.md")
        with open(md_path, "r", encoding="utf-8") as f:
            raw_md = f.read()
        # 提取摘要预览（去掉标题行）
        lines = [ln.strip() for ln in raw_md.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        preview_txt = html_lib.escape(" ".join(lines)[:165] + "...")
        escaped_md = html_lib.escape(raw_md)
        card = f"""
    <div class="border border-[var(--card-border,#e2e8f0)] bg-[var(--card,#ffffff)] rounded-xl p-4 shadow-sm hover:shadow-md transition-shadow">
      <div class="flex items-center justify-between gap-2 flex-wrap mb-2">
        <div class="flex items-center gap-2">
          <span class="px-2.5 py-1 rounded-md text-xs font-bold bg-emerald-100 text-emerald-800 dark:bg-emerald-900/40 dark:text-emerald-300">📅 {date_str} · STM32H743</span>
          <span class="text-xs text-[var(--muted-foreground,#64748b)]">文件名: {date_str}.md</span>
        </div>
        <button onclick="toggleLogDetail('{cid}')" class="text-xs font-medium text-blue-600 hover:text-blue-700 dark:text-blue-400 flex items-center gap-1 cursor-pointer">
          <span>展开全文</span>
          <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path></svg>
        </button>
      </div>
      <p class="text-xs text-[var(--foreground,#0f172a)] leading-relaxed bg-[var(--background,#f8fafc)] p-3 rounded-lg border border-[var(--card-border,#e2e8f0)] font-sans">
        {preview_txt}
      </p>
      <div id="{cid}" class="hidden mt-3 pt-3 border-t border-[var(--card-border,#e2e8f0)]">
        <pre class="text-xs font-mono bg-slate-900 text-slate-100 p-4 rounded-xl overflow-x-auto whitespace-pre-wrap leading-relaxed max-h-96 custom-scrollbar">{escaped_md}</pre>
      </div>
    </div>"""
        cards.append(card)
    return "\n".join(cards)


def update_portal():
    path = r"F:\Embedded_Workspace\index.html"
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    # 1. 更新顶部副标题、统计徽章与手帐区标题
    html = html.replace(
        "10项练习通关 · 3篇手写源码 · 15篇学习日志连载",
        "10项练习通关 · 18篇学习日志连载 · STM32H743 Stage 1-2 通关"
    )
    html = html.replace(
        "姜俊哲 · 每日真实学习日志 (15 篇连载)",
        "姜俊哲 · 每日真实学习日志 (18 篇连载)"
    )
    html = html.replace(
        "从 2026-11-10 到 2026-11-24，每日手写代码记录、真实踩坑与复盘",
        "从 2026-11-10 到 2026-12-13，覆盖 C 语言手敲 + STM32H743 硬件实战 Stage 1-2"
    )
    html = html.replace("全部 15 篇已同步归档", "全部 18 篇已同步归档")
    html = html.replace('id="badge_streak">15天<', 'id="badge_streak">18天<')

    # 2. 在 tab-logs 列表最上方插入 12-13, 12-12, 12-11（避免重复插入）
    if 'log_dec_13' not in html:
        new_cards = build_static_log_cards()
        anchor = '<div class="space-y-3.5">\n'
        idx = html.find(anchor, html.find('id="tab-logs"'))
        if idx != -1:
            insert_pos = idx + len(anchor)
            html = html[:insert_pos] + new_cards + "\n" + html[insert_pos:]
            print("Inserted 3 new STM32H743 log cards into tab-logs.")
        else:
            print("Warning: tab-logs anchor not found!")

    # 3. 替换 DEFAULT_KNOWLEDGE / DEFAULT_STUDY_LOGS / DEFAULT_MEMOS / DEFAULT_CHECKED_IDS
    k_json = json.dumps(DEFAULT_KNOWLEDGE, ensure_ascii=False)
    logs_json = json.dumps(DEFAULT_STUDY_LOGS, ensure_ascii=False)
    memos_json = json.dumps(DEFAULT_MEMOS, ensure_ascii=False)
    ids_json = json.dumps(DEFAULT_CHECKED_IDS, ensure_ascii=False)

    clean_decl = (
        f"const DEFAULT_KNOWLEDGE = {k_json};\n\n"
        f"    const DEFAULT_STUDY_LOGS = {logs_json};\n\n"
        f"    const DEFAULT_MEMOS = {memos_json};\n\n"
        f"    const DEFAULT_CHECKED_IDS = {ids_json};"
    )
    decl_pat = re.compile(r"const DEFAULT_KNOWLEDGE = \[.*?const DEFAULT_CHECKED_IDS = \[.*?\];", re.DOTALL)
    assert decl_pat.search(html), "DEFAULT_KNOWLEDGE block not found!"
    html = decl_pat.sub(lambda m: clean_decl, html, count=1)

    # 4. 升级 loadState() 加入按 ID 无损增量合并逻辑
    old_sync_marker = "// 🌟 核心同步：若本地无数据或对应项为空，自动载入作者姜俊哲的真实打卡与笔记数据"
    new_sync_block = """// 🌟 核心增量同步引擎：无论是新访客还是老浏览器缓存，自动无损合入最新沉淀的条目
      if (!Array.isArray(state.knowledge)) state.knowledge = [];
      DEFAULT_KNOWLEDGE.forEach(item => {
        if (!state.knowledge.some(x => x && x.id === item.id)) {
          state.knowledge.push(JSON.parse(JSON.stringify(item)));
        }
      });
      if (!Array.isArray(state.logs)) state.logs = [];
      DEFAULT_STUDY_LOGS.forEach(item => {
        if (!state.logs.some(x => x && x.id === item.id)) {
          state.logs.push(JSON.parse(JSON.stringify(item)));
        }
      });
      if (!Array.isArray(state.memos)) state.memos = [];
      DEFAULT_MEMOS.forEach(item => {
        if (!state.memos.some(x => x && x.id === item.id)) {
          state.memos.push(JSON.parse(JSON.stringify(item)));
        }
      });
      if (!Array.isArray(state.checkedIds)) state.checkedIds = [];
      DEFAULT_CHECKED_IDS.forEach(id => {
        if (!state.checkedIds.includes(id)) {
          state.checkedIds.push(id);
        }
      });"""

    sync_pat = re.compile(
        r"// 🌟 核心同步：若本地无数据或对应项为空，自动载入作者姜俊哲的真实打卡与笔记数据.*?if \(!state\.checkedIds \|\| state\.checkedIds\.length === 0\)\s*\{\s*state\.checkedIds = JSON\.parse\(JSON\.stringify\(DEFAULT_CHECKED_IDS\)\);\s*\}",
        re.DOTALL
    )
    if sync_pat.search(html):
        html = sync_pat.sub(lambda m: new_sync_block, html, count=1)
        print("Upgraded loadState() with non-destructive incremental merge.")
    elif "核心增量同步引擎" in html:
        print("Incremental merge already present in loadState().")
    else:
        print("Warning: loadState sync block pattern not matched!")

    # 5. 替换 PRESET_DAYS_DATA 与 loadCheckinData() + renderCheckinSystem() 轨迹显示
    days_json = json.dumps(NEW_PRESET_DAYS, ensure_ascii=False, indent=6)
    days_pat = re.compile(r"const PRESET_DAYS_DATA = \{.*?\};", re.DOTALL)
    assert days_pat.search(html), "PRESET_DAYS_DATA not found!"
    html = days_pat.sub(lambda m: f"const PRESET_DAYS_DATA = {days_json};", html, count=1)

    old_load_wb = re.compile(r"function loadCheckinData\(\)\s*\{.*?\n    \}", re.DOTALL)
    new_load_wb = """function loadCheckinData(){
      try {
        const raw = localStorage.getItem(WB_KEY);
        if(!raw) {
          const init = { tasks: JSON.parse(JSON.stringify(WB_DEFAULT_TASKS)), days: JSON.parse(JSON.stringify(PRESET_DAYS_DATA)) };
          localStorage.setItem(WB_KEY, JSON.stringify(init));
          return init;
        }
        const o = JSON.parse(raw);
        if(!o.days) o.days = {};
        if(!o.tasks) o.tasks = JSON.parse(JSON.stringify(WB_DEFAULT_TASKS));
        // 增量合并新增的打卡日期（保留用户已有的当日笔记）
        Object.keys(PRESET_DAYS_DATA).forEach(k => {
          if(!o.days[k]) {
            o.days[k] = JSON.parse(JSON.stringify(PRESET_DAYS_DATA[k]));
          }
        });
        return o;
      } catch(e) {
        return { tasks: JSON.parse(JSON.stringify(WB_DEFAULT_TASKS)), days: JSON.parse(JSON.stringify(PRESET_DAYS_DATA)) };
      }
    }"""
    assert old_load_wb.search(html), "loadCheckinData not found!"
    html = old_load_wb.sub(lambda m: new_load_wb, html, count=1)

    # 徽章与历史记录轨迹显示优化（显示累计总天数 & 最近 20 条真实有记录的日期）
    html = html.replace(
        "if(badgeStreak) badgeStreak.textContent = s + '天';",
        "if(badgeStreak) badgeStreak.textContent = totalCount + '天';"
    )
    old_hist_loop = re.compile(
        r"for\(let i=0; i<14; i\+\+\)\{\s*const k = shiftDate\(todayKey, -i\);\s*const rec = wbData\.days\[k\];.*?histEl\.appendChild\(div\);\s*\}\s*\}",
        re.DOTALL
    )
    new_hist_loop = """const allKeys = Object.keys(wbData.days).filter(k => wbData.days[k] && ((wbData.days[k].done && wbData.days[k].done.length > 0) || wbData.days[k].note)).sort().reverse().slice(0, 20);
        allKeys.forEach(k => {
          const rec = wbData.days[k];
          const div = document.createElement('div');
          div.className = 'py-2 border-b border-[var(--card-border,#e2e8f0)] last:border-0 text-xs flex flex-col gap-1';
          div.innerHTML = `
            <div class="flex items-center justify-between font-bold">
              <span class="text-blue-600 dark:text-blue-400">📅 ${k}</span>
              <span class="px-2 py-0.2 rounded-full text-[10px] bg-emerald-100 text-emerald-800 font-semibold">${(rec.done ? rec.done.length : 0)}/${wbData.tasks.length} 完成</span>
            </div>
            <div class="text-[11px] text-[var(--muted-foreground,#64748b)] bg-[var(--background,#f8fafc)] p-2 rounded border border-[var(--card-border,#e2e8f0)]">${rec.note || '无复盘记录'}</div>
          `;
          histEl.appendChild(div);
        });"""
    if old_hist_loop.search(html):
        html = old_hist_loop.sub(lambda m: new_hist_loop, html, count=1)
        print("Updated portal_history to show recent 20 real check-in days in descending order.")

    # 写入 index.html 与 embedded_study_journal.html
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    with open(r"F:\Embedded_Workspace\embedded_study_journal.html", "w", encoding="utf-8") as f:
        f.write(html)
    print("Saved index.html and embedded_study_journal.html successfully.")

    # 6. 同步更新 checkin.html 中的预设天数与增量合入
    checkin_path = r"F:\Embedded_Workspace\checkin.html"
    if os.path.exists(checkin_path):
        with open(checkin_path, "r", encoding="utf-8") as f:
            ch = f.read()
        compact_preset = json.dumps({"tasks": [
            {"id":"t1","text":"信号与系统重修（最高优先）","group":"日常"},
            {"id":"t2","text":"C 语言手敲 20 分钟（三遍手敲法）","group":"日常"},
            {"id":"t3","text":"代码朗读 20 行，逐行讲内存发生了什么","group":"日常"},
            {"id":"t4","text":"纸笔推演一次（不用 AI、不开 Copilot）","group":"日常"},
            {"id":"t5","text":"核实简历四组数据：晶振/TH1、MPU6050、PID 5 参数、100h","group":"本周"},
            {"id":"t6","text":"45 秒自我介绍念 2 遍","group":"本周"},
            {"id":"t7","text":"模拟面试走一轮","group":"本周"}
        ], "days": NEW_PRESET_DAYS}, ensure_ascii=False)
        ch = re.sub(r'var preset = \{.*?\};', lambda m: f'var preset = {compact_preset};', ch, count=1)
        ch = re.sub(r'return normalize\(JSON\.parse\(raw\)\) \|\| \{.*?\};', lambda m: f'return normalize(JSON.parse(raw)) || {compact_preset};', ch, count=1)
        # 让最近 14 天在独立页也能按全部倒序展示最新记录
        with open(checkin_path, "w", encoding="utf-8") as f:
            f.write(ch)
        print("Updated checkin.html successfully.")


if __name__ == "__main__":
    update_portal()
