"""Meryu 的 VS Code 语法高亮。"""

# 每行依次为色板角色、语义选择器、TextMate 作用域。语言服务接管后沿用同一配色。
_ROLES = (
    ("comment", "comment", ("comment", "punctuation.definition.comment")),
    ("documentation", "comment.documentation", (
        "comment.block.documentation", "comment.block.javadoc", "comment.line.documentation",
        "comment.line.double-slash.documentation", "comment.line.triple-slash.documentation",
        "comment.line.double-dash.documentation", "comment.documentation",
        "string.quoted.docstring", "string.quoted.docstring punctuation.definition.string",
    )),
    ("punctuation", "", ("punctuation", "meta.brace")),
    # TS/JS 的 const 绑定和大写属性都会落到 variable.other.constant，并不等同于枚举成员。
    ("variable", "variable variable.readonly", (
        "variable", "variable.other.constant", "meta.embedded", "meta.template.expression",
    )),
    ("parameter", "parameter", ("variable.parameter",)),
    ("property", "property property.readonly event", (
        "variable.other.property", "variable.other.object.property", "variable.object.property",
        "variable.other.constant.property", "variable.other.constant.object.property",
        "meta.object-literal.key", "support.type.property-name", "support.variable.property",
    )),
    ("keyword", "keyword modifier", (
        "keyword", "storage", "storage.modifier", "variable.language", "keyword.operator.new",
        "keyword.operator.expression", "keyword.operator.logical.python", "keyword.operator.word",
    )),
    ("operator", "operator", ("keyword.operator", "storage.type.function.arrow")),
    ("function", "function.declaration function.definition method.declaration method.definition macro", (
        "entity.name.function", "variable.function",
    )),
    # TS/JS 的声明和调用共用 entity.name.function，只在调用上下文中降低函数名的亮度。
    ("call", "function method", (
        "meta.function-call entity.name.function", "meta.method-call entity.name.function",
        "meta.function.call entity.name.function", "meta.function-call.generic.python",
        "entity.name.function.call", "entity.name.function.member", "entity.name.function.support.go",
        "entity.name.function.tagged-template", "support.function",
    )),
    ("className", "class type interface struct enum typeParameter namespace decorator", (
        "entity.name.type", "entity.name.class", "entity.other.inherited-class", "entity.name.namespace",
        "support.class", "support.type", "storage.type.primitive", "entity.name.function.decorator",
    )),
    ("builtin", "function.defaultLibrary method.defaultLibrary variable.defaultLibrary", (
        "support.function.builtin", "support.function.magic", "support.variable.magic", "support.variable.language",
        "entity.name.function.support.builtin.go",
    )),
    ("constant", "enumMember", (
        "constant", "variable.other.enummember", "support.constant",
        "constant.character.escape", "constant.other.color",
    )),
    ("number", "number", ("constant.numeric",)),
    ("string", "string", ("string", "punctuation.definition.string")),
    ("regex", "regexp", ("string.regexp", "constant.regexp")),
    ("tag", "", ("entity.name.tag", "punctuation.definition.tag", "entity.name.selector")),
    ("attrName", "", ("entity.other.attribute-name",)),
    ("attrValue", "", ("meta.tag string.quoted", "support.constant.property-value")),
    ("inserted", "", ("markup.inserted", "meta.diff.header.to")),
    ("deleted", "", ("markup.deleted", "meta.diff.header.from")),
)


def syntax_colors(spec: dict) -> dict:
    """从当前昼夜色板生成可直接并入 VS Code 主题的高亮字段。"""
    v = spec["vars"]
    colors = spec["syntax"] | spec["detail"]
    tokens = []
    semantic = {}
    for role, selectors, scopes in _ROLES:
        color = colors[role]
        tokens.append({"scope": list(scopes), "settings": {"foreground": color}})
        for selector in selectors.split():
            semantic[selector] = color

    tokens.extend([
        {"scope": ["markup.heading", "entity.name.section"],
         "settings": {"foreground": v["line"], "fontStyle": "bold"}},
        {"scope": "markup.bold", "settings": {"fontStyle": "bold"}},
        {"scope": "markup.italic", "settings": {"fontStyle": "italic"}},
        {"scope": "markup.strikethrough", "settings": {"fontStyle": "strikethrough"}},
        {"scope": "markup.inline.raw", "settings": {"foreground": v["opticSoft"]}},
        {"scope": ["markup.underline.link", "string.other.link"],
         "settings": {"foreground": v["optic"], "fontStyle": "underline"}},
        {"scope": ["markup.changed", "meta.diff.range"], "settings": {"foreground": v["line"]}},
        {"scope": "invalid.illegal", "settings": {"foreground": v["seal"]}},
    ])
    return {"tokenColors": tokens, "semanticHighlighting": True, "semanticTokenColors": semantic}
