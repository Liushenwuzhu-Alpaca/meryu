-- 仅管理预览版的两个昼夜主题。目录与 Tern 的配置路径规则一致。
local tern = require("tern")

local function env(name: string): string?
    local value = tern.getenv(name)
    return if value and value ~= "" then value else nil
end

local function config_dir(): string
    local custom = env("TERN_CONFIG_DIR")
    if custom then return custom end
    local mac = string.match(tern.plugin.data, "^(.-/Library/Application Support/Tern)/")
    if mac then return mac end
    local appdata = env("APPDATA")
    if appdata then return appdata .. "/Tern" end
    return (env("XDG_CONFIG_HOME") or (env("HOME") or "~") .. "/.config") .. "/tern"
end

local dir = config_dir() .. "/themes"
local files = {
    "dark-meryu-preview.json",
    "light-meryu-preview.json",
    "dark-meryu-observatory-preview.css",
    "light-meryu-observatory-preview.css",
}

local function sync()
    tern.fs.mkdir(dir)
    for _, name in files do
        local target = dir .. "/" .. name
        local source = tern.fs.read("themes/" .. name)
        if not tern.fs.exists(target) or tern.fs.read(target) ~= source then
            tern.fs.write(target, source)
        end
    end
end

local function remove()
    for _, name in files do
        local target = dir .. "/" .. name
        if tern.fs.exists(target) then tern.fs.remove(target) end
    end
end

local ok, err = pcall(sync)
if not ok then tern.log.error("Meryu Preview 同步失败", err) end

local function command(id, title, action)
    tern.command({
        id = id,
        title = title,
        run = function(cx)
            local done, result = pcall(action)
            if done then
                cx:toast("success", title .. "完成", dir)
            else
                cx:toast("error", title .. "失败", tostring(result))
            end
        end,
    })
end

command("sync", "同步 Meryu Preview 主题", sync)
command("remove", "移除 Meryu Preview 主题文件", remove)
