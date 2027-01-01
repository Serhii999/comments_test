import html
import re
from urllib.parse import urlsplit
from xml.etree import ElementTree


class MarkupError(ValueError):
    pass


class MarkupValidator:
    """Validates comment text against the allowed XHTML subset and returns it in canonical form."""

    ALLOWED_TAGS = {
        "a": {"href", "title"},
        "code": set(),
        "i": set(),
        "strong": set(),
    }
    ALLOWED_SCHEMES = {"http", "https", "mailto"}
    MAX_DEPTH = 20

    # A "<" starts markup only when followed by a letter, "/", "!" or "?".
    MARKUP_START = re.compile(r"<(?=[A-Za-z/!?])")
    TAG = re.compile(r"""<(?P<close>/?)(?P<name>[A-Za-z][A-Za-z0-9]*)(?P<attrs>(?:\s+[^\s"'<>/=]+(?:\s*=\s*(?:"[^"<]*"|'[^'<]*'))?)*)\s*(?P<selfclose>/?)>""")
    ATTR = re.compile(r"""\s+(?P<name>[^\s"'<>/=]+)(?:\s*=\s*(?:"(?P<dq>[^"<]*)"|'(?P<sq>[^'<]*)'))?""")
    ENTITY = re.compile(r"&(?:#\d{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
    CONTROL_CHARS = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f\ud800-\udfff￾￿]")

    def clean(self, source):
        source = self.CONTROL_CHARS.sub("", source.replace("\r\n", "\n").replace("\r", "\n")).strip()
        output = []
        plain = []
        stack = []
        position = 0

        while True:
            start = self.MARKUP_START.search(source, position)
            end = start.start() if start else len(source)
            chunk = self._decode(source[position:end])
            plain.append(chunk)
            output.append(html.escape(chunk, quote=False))
            if not start:
                break

            match = self.TAG.match(source, end)
            if not match:
                raise MarkupError("Malformed HTML tag.")
            position = match.end()
            output.append(self._handle_tag(match, stack))

        if stack:
            raise MarkupError(f"Tag <{stack[-1]}> is not closed.")
        if not "".join(plain).strip():
            raise MarkupError("Comment text cannot be empty.")

        result = "".join(output)
        self._ensure_well_formed(result)
        return result

    def _handle_tag(self, match, stack):
        name = match["name"]
        if name not in self.ALLOWED_TAGS:
            raise MarkupError(f"Tag <{name}> is not allowed.")
        if match["selfclose"]:
            raise MarkupError(f"Tag <{name}> must have a closing tag.")

        if match["close"]:
            if match["attrs"]:
                raise MarkupError(f"Closing tag </{name}> cannot have attributes.")
            if not stack or stack[-1] != name:
                raise MarkupError(f"Unexpected closing tag </{name}>.")
            stack.pop()
            return f"</{name}>"

        if name == "a" and "a" in stack:
            raise MarkupError("Links cannot be nested.")
        if len(stack) >= self.MAX_DEPTH:
            raise MarkupError("Tags are nested too deeply.")

        attrs = self._parse_attrs(name, match["attrs"])
        stack.append(name)
        rendered = "".join(f' {key}="{html.escape(value, quote=True)}"' for key, value in attrs.items())
        return f"<{name}{rendered}>"

    def _parse_attrs(self, tag, raw):
        attrs = {}
        for match in self.ATTR.finditer(raw):
            key = match["name"]
            if key not in self.ALLOWED_TAGS[tag]:
                raise MarkupError(f'Attribute "{key}" is not allowed in <{tag}>.')
            if key in attrs:
                raise MarkupError(f'Duplicate attribute "{key}".')
            value = match["dq"] if match["dq"] is not None else match["sq"]
            if value is None:
                raise MarkupError(f'Attribute "{key}" must have a quoted value.')
            value = self.CONTROL_CHARS.sub("", self._decode(value))
            if key == "href":
                value = self._clean_href(value)
            attrs[key] = value
        return attrs

    def _clean_href(self, value):
        value = value.strip()
        if not value:
            return ""
        error = MarkupError("Link must start with http://, https:// or mailto:.")
        if any(char.isspace() for char in value):
            raise error
        try:
            parts = urlsplit(value)
        except ValueError:
            raise error
        scheme = parts.scheme.lower()
        if scheme not in self.ALLOWED_SCHEMES:
            raise error
        if scheme in {"http", "https"} and not parts.netloc:
            raise error
        if scheme == "mailto" and not parts.path:
            raise error
        return value

    def _decode(self, text):
        decoded = self.ENTITY.sub(lambda match: html.unescape(match[0]), text)
        return self.CONTROL_CHARS.sub("", decoded)

    @staticmethod
    def _ensure_well_formed(markup):
        try:
            ElementTree.fromstring(f"<root>{markup}</root>")
        except ElementTree.ParseError:
            raise MarkupError("Comment text is not valid XHTML.")
