"""Comment generation via Claude CLI (claude command)."""

from __future__ import annotations

from linkedin_worker.messaging.comment_prompts import (
    COMMENT_SYSTEM_PROMPT_CONTEXTUAL,
    COMMENT_SYSTEM_PROMPT_GDC,
    build_comment_prompt_contextual,
    build_comment_prompt_gdc,
)
from linkedin_worker.messaging.generator import _generate_text
from linkedin_worker.utils.logging import log


class CommentGenerator:
    """Generates LinkedIn comments using Claude CLI."""

    async def generate_gdc_comment(
        self, post_text: str, author_name: str,
    ) -> str:
        """Generate a comment for a GDC-related post."""
        user_prompt = build_comment_prompt_gdc(post_text, author_name)
        log.debug(f"Generating GDC comment for {author_name}...")

        comment = _generate_text(user_prompt, COMMENT_SYSTEM_PROMPT_GDC)
        return _clean_comment(comment)

    async def generate_contextual_comment(
        self, post_text: str, author_name: str, author_headline: str = "",
    ) -> str:
        """Generate a contextual comment for any post."""
        user_prompt = build_comment_prompt_contextual(
            post_text, author_name, author_headline,
        )
        log.debug(f"Generating contextual comment for {author_name}...")

        comment = _generate_text(user_prompt, COMMENT_SYSTEM_PROMPT_CONTEXTUAL)
        return _clean_comment(comment)


def _clean_comment(comment: str) -> str:
    """Clean up generated comment text. Returns empty string for SKIP signals."""
    stripped = comment.strip()
    # Claude returns "SKIP" when the post isn't relevant
    if stripped.upper() == "SKIP":
        return ""
    if stripped.startswith('"') and stripped.endswith('"'):
        stripped = stripped[1:-1]
    stripped = stripped.replace(" — ", ", ").replace("—", ",")
    return stripped
