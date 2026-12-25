-- Meryu 窗口入口：把随插件发布的主题同步进 Tern 的主题目录。
-- Tern 插件无法直接向主题选择器注册主题，只能把文件放进 <config>/themes/，
-- 由 Tern 的目录监视在约一秒内载入（见 docs/src/guides/themes.md）。

local tern = require("tern")

local THEMES = {
    "dark-meryu.json",
    "light-meryu.json",
    "dark-meryu-observatory.css",
    "light-meryu-observatory.css",
}

local function env(name: string): string?
    local value = tern.getenv(name)
    if value ~= nil and value ~= "" then
        return value
    end
    return nil
end

-- <config> 的取法对齐 docs/src/concepts/packages.md 的 Directories 表
local function config_dir(): string
    local custom = env("TERN_CONFIG_DIR")
    if custom then
        return custom
    end
    -- macOS 的 <state> 与 <config> 同为 Application Support/Tern
    local mac = string.match(tern.plugin.data, "^(.-/Library/Application Support/Tern)/")
    if mac then
        return mac
    end
    local appdata = env("APPDATA")
    if appdata then
        return appdata .. "/Tern"
    end
    local xdg = env("XDG_CONFIG_HOME")
    if xdg then
        return xdg .. "/tern"
    end
    return (env("HOME") or "~") .. "/.config/tern"
end

local function themes_dir(): string
    return config_dir() .. "/themes"
end

-- 内容一致时不写，避免每个窗口加载都触发 Tern 的主题重载
local function sync(): number
    local dir = themes_dir()
    tern.fs.mkdir(dir)
    local written = 0
    for _, name in THEMES do
        local source = tern.fs.read("themes/" .. name)
        local target = dir .. "/" .. name
        local ok, current = pcall(tern.fs.read, target)
        if not ok or current ~= source then
            tern.fs.write(target, source)
            written += 1
        end
    end
    return written
end

local function remove(): number
    local dir = themes_dir()
    local removed = 0
    for _, name in THEMES do
        local target = dir .. "/" .. name
        if tern.fs.exists(target) then
            tern.fs.remove(target)
            removed += 1
        end
    end
    return removed
end

local ok, err = pcall(sync)
if not ok then
    tern.log.error("Meryu 主题同步失败", err)
end

tern.command({
    id = "sync",
    title = "同步 Meryu 主题",
    icon = "crescent",
    run = function(cx)
        local done, result = pcall(sync)
        if done then
            cx:toast("success", "Meryu 主题已就绪", `更新 {result} 个文件 · {themes_dir()}`)
        else
            cx:toast("error", "Meryu 主题同步失败", tostring(result))
        end
    end,
})

tern.command({
    id = "remove",
    title = "移除 Meryu 主题文件",
    icon = "trash",
    run = function(cx)
        local done, result = pcall(remove)
        if done then
            cx:toast("info", "已移除 Meryu 主题文件", `删除 {result} 个文件；停用插件前执行，避免下次加载又写回`)
        else
            cx:toast("error", "移除失败", tostring(result))
        end
    end,
})

-- 以 2000-01-06 18:14 UTC 的朔为起点，按平均朔望月匀速推算，不是星历。
local NEW_MOON = 947182440
local DAY = 86400
local LUNATION = 29.530588853 * DAY
local PHASES = { "新月", "峨眉月", "上弦月", "盈凸月", "满月", "亏凸月", "下弦月", "残月" }

local function moon_view(now: number)
    local phase = (now - NEW_MOON) % LUNATION / LUNATION
    local name = PHASES[math.floor(phase * 8 + 0.5) % 8 + 1]
    local light = (1 - math.cos(2 * math.pi * phase)) / 2
    local percent = string.format("%.0f%%", light * 100)
    local quarter = math.floor(phase * 4) + 1
    local next_name = PHASES[quarter % 4 * 2 + 1]
    local next_time = math.floor(now + (quarter / 4 - phase) * LUNATION)
    return {
        text = `约{name} · {percent}`,
        tone = "accent",
        value = light,
        card = {
            { id = "phase", label = "月相估算", text = name, tone = "accent" },
            { id = "age", label = "月龄", text = string.format("约 %.1f 天", phase * LUNATION / DAY) },
            { id = "light", label = "照明比例", text = percent, meter = light },
            { id = "next", label = `下次{next_name}`, text = os.date("!约 %Y-%m-%d UTC", next_time) },
            { id = "note", text = "按平均朔望月离线估算，日期可能有偏差", tone = "muted" },
        },
    }
end

local function clock_view(now: number)
    local civil = os.date("*t", now)
    local time = string.format("%02d:%02d", civil.hour, civil.min)
    local minute = civil.min / 60
    local progress = now % DAY / DAY
    -- J2000.0 起算的格林尼治平恒星时，以 UTC 近似 UT1，显示到分钟。
    local days = (now - 946728000) / DAY
    local gmst = math.floor((18.697374558 + 24.06570982441908 * days) % 24 * 60)
    return {
        text = time,
        value = progress,
        card = {
            -- 观测站主题把这两行的进度分别绘为本地时针、分针。
            { id = "hour", label = "本地时间", text = time, tone = "accent", meter = (civil.hour % 12 + minute) / 12 },
            { id = "minute", label = "本地日期", text = os.date("%Y-%m-%d", now), meter = minute },
            { text = "天文计时", heading = true },
            { label = "UTC", text = os.date("!%Y-%m-%d %H:%M", now) },
            { label = "格林尼治平恒星时", text = string.format("约 %02d:%02d", math.floor(gmst / 60), gmst % 60) },
            { label = "UTC 日进度", text = string.format("%.1f%%", progress * 100), meter = progress },
        },
    }
end

-- 两个仪表与焦点窗格无关，按需各生成一份视图。仅在有视图时清除宿主的格式化缓存。
local moon, clock

tern.chrome.widget("moon", {
    name = "Meryu · 月相",
    description = "离线估算月龄、照明比例和下个关键月相",
    icon = "crescent",
    styles = { "ring", "bar", "text" },
    render = function()
        moon = moon or moon_view(os.time())
        return moon
    end,
})

tern.chrome.widget("clock", {
    name = "Meryu · 天文钟",
    description = "本地时间、UTC、格林尼治平恒星时和 UTC 日进度",
    icon = "clock",
    styles = { "ring", "bar", "text" },
    render = function()
        clock = clock or clock_view(os.time())
        return clock
    end,
})

-- 一次性计时器按墙钟对齐到下一分钟，避免休眠或回调延迟造成累积漂移。
local function tick()
    tern.timer((60 - os.time() % 60) * 1000, tick)
    if moon or clock then
        moon, clock = nil, nil
        tern.chrome.refresh()
    end
end

tick()
