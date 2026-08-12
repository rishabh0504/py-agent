import html
import re


class MarkdownRenderer:
    """Reusable Markdown to HTML converter for PySide rich text previews."""

    @staticmethod
    def render_markdown(text: str) -> str:
        if not text:
            return ""

        # Handle fenced code blocks (both closed ```lang\n...``` AND unclosed ```lang\n...)
        code_blocks = []

        def save_code_block(match):
            lang = match.group(1) or ""
            code_content = match.group(2)
            code_blocks.append((lang, code_content))
            return f"___CODE_BLOCK_{len(code_blocks) - 1}___"

        # 1. Match completed code blocks
        processed = re.sub(
            r"```(\w*)\n?(.*?)```", save_code_block, text, flags=re.DOTALL
        )

        # 2. Match unclosed code blocks (for real-time streaming tokens)
        def save_unclosed_code_block(match):
            lang = match.group(1) or ""
            code_content = match.group(2)
            code_blocks.append((lang, code_content))
            return f"___CODE_BLOCK_{len(code_blocks) - 1}___"

        processed = re.sub(
            r"```(\w*)\n?(.*)$",
            save_unclosed_code_block,
            processed,
            flags=re.DOTALL,
        )

        # Escape HTML entities on non-code content
        escaped = html.escape(processed)

        # 3. Inline Code (`code`)
        escaped = re.sub(
            r"`([^`]+)`",
            r'<code style="background-color: #f0efe9; border-radius: 4px; padding: 2px 6px; font-family: monospace, SFMono-Regular, Consolas, sans-serif; font-size: 12px; color: #d97757;">\1</code>',
            escaped,
        )

        # 4. Headings (# Heading)
        escaped = re.sub(
            r"^### (.*?)$",
            r'<h3 style="font-size: 14px; font-weight: bold; margin: 4px 0 2px 0; color: #1d1d1f;">\1</h3>',
            escaped,
            flags=re.MULTILINE,
        )
        escaped = re.sub(
            r"^## (.*?)$",
            r'<h2 style="font-size: 15px; font-weight: bold; margin: 6px 0 2px 0; color: #1d1d1f;">\1</h2>',
            escaped,
            flags=re.MULTILINE,
        )
        escaped = re.sub(
            r"^# (.*?)$",
            r'<h1 style="font-size: 16px; font-weight: bold; margin: 8px 0 4px 0; color: #1d1d1f;">\1</h1>',
            escaped,
            flags=re.MULTILINE,
        )

        # 5. Bold & Italics
        escaped = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", escaped)
        escaped = re.sub(r"\*(.*?)\*", r"<i>\1</i>", escaped)

        # 6. Bullet Lists (- item or * item) including nested lists
        lines = escaped.split("\n")
        in_list = False
        formatted_lines = []

        for line in lines:
            list_match = re.match(r"^\s*[\-\*]\s+(.*)$", line)
            if list_match:
                item_content = list_match.group(1).strip()
                if not in_list:
                    formatted_lines.append(
                        '<ul style="margin: 2px 0; padding-left: 16px; list-style-type: disc;">'
                    )
                    in_list = True
                formatted_lines.append(
                    f'<li style="margin: 1px 0;">{item_content}</li>'
                )
            else:
                if in_list:
                    formatted_lines.append("</ul>")
                    in_list = False
                formatted_lines.append(line)

        if in_list:
            formatted_lines.append("</ul>")

        rendered = "\n".join(formatted_lines)

        # Clean up extra newlines before converting linebreaks
        rendered = re.sub(r"\n{3,}", "\n\n", rendered)

        # 7. Convert text newlines cleanly without adding extra breaks around block elements
        rendered = re.sub(r"\n", "<br/>", rendered)

        # Strip extra <br/> tags inside and around <ul>, <li>, <h3>, <div> block elements
        rendered = re.sub(
            r"(</h[1-3]>|</ul>|</li>|</div>|___CODE_BLOCK_\d+___)<br/>",
            r"\1",
            rendered,
        )
        rendered = re.sub(
            r"<br/>(<h[1-3]>|<ul>|<ul[^>]*>|<li>|<li[^>]*>|<div>|___CODE_BLOCK_\d+___)",
            r"\1",
            rendered,
        )
        rendered = re.sub(
            r"(<ul[^>]*>)<br/>",
            r"\1",
            rendered,
        )

        # 8. Restore Code Blocks into styled HTML pre/code boxes
        for idx, (lang, code_content) in enumerate(code_blocks):
            escaped_code = html.escape(code_content)
            lang_label = (
                f'<div style="font-size: 10px; color: #8e8e86; font-weight: bold; margin-bottom: 2px;">{lang.upper()}</div>'
                if lang
                else ""
            )
            block_html = (
                f'<div style="background-color: #f4f3ef; border: 1px solid #e2e1db; '
                f'border-radius: 6px; padding: 6px 10px; margin: 4px 0px; font-family: monospace, SFMono-Regular, Consolas, sans-serif; font-size: 12px; color: #1d1d1f;">'
                f"{lang_label}<pre style='margin:0; white-space: pre-wrap;'>{escaped_code}</pre></div>"
            )
            rendered = rendered.replace(f"___CODE_BLOCK_{idx}___", block_html)

        return rendered
