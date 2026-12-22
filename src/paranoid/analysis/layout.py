"""Layout: the page's sections, rows and groups, shared by the page and the plots. See docs/specs/analysis/tables.md.

A section is the result rows of one setting. A group is the sections that differ only in how a model is played,
so a comparison plot can put every row of one skin, seed set and noise setting on one axis.
"""

from dataclasses import dataclass, replace

import pandas as pd

from paranoid.harness import ModelRow

from .keys import ResultKey, Setting, compared, keys_in, label, rows_of
from .names import DEFAULTS, PLAYED, heading, played, row_label
from .pool import scored

LATER = ("game_rounds", "tools", "warm_up", "rolling", "tool_choice", "inertia", "prompt_hash", "generator_version", "release")


def section_order(setting: Setting) -> tuple:
    """Skin, public first, own_scale unset first then rising, then each later field, a default before any other.

    A field with no default, such as release, sorts by its value, so two settings never tie.
    """
    later = []
    for field in LATER:
        value = getattr(setting, field)
        if value is None or (field in DEFAULTS and value == DEFAULTS[field]):
            later.append((0, ""))
        else:
            later.append((1, str(value) if isinstance(value, str) else value))
    scale = setting.own_scale
    return (setting.skin, setting.seed_set != "public", scale is not None, scale or 0.0, *later)


def row_order(keys: list[ResultKey], heads: pd.DataFrame, models: list[ModelRow] | None) -> list[ResultKey]:
    """The models file's order, provider rows first, else by headline descending. A tie goes to the label."""
    headline = {key: float(rows_of(heads, key)["headline"].iloc[0]) for key in keys}
    place: dict[str, tuple[int, int, int]] = {}
    for index, row in enumerate(models or []):
        place.setdefault(row.id, (0, 0 if row.kind != "llm" else 1, index))
    reasoning = {row.id: row.reasoning for row in models or []}

    def order(key: ResultKey) -> tuple:
        if key.model in place:
            settings = reasoning[key.model]
            step = settings.index(key.reasoning) if key.reasoning in settings else len(settings)
            return (*place[key.model], step, 0.0, label(key), key.setting.harness_version)
        return (1, 0, 0, 0, -headline[key], label(key), key.setting.harness_version)

    return sorted(keys, key=order)


def group_of(setting: Setting) -> Setting:
    """The setting with every knob of `PLAYED` at its default, and no harness version: what a group shares."""
    return replace(compared(setting), **{name: DEFAULTS[name] for name in PLAYED})


@dataclass(frozen=True)
class Layout:
    """The page's result rows in page order, and how each section, group and row is named."""

    keys: list[ResultKey]
    settings: list[Setting]  # one per section, compared, in section order
    twins: frozenset[ResultKey]  # rows that differ from another in harness_version alone

    def heading_of(self, setting: Setting) -> str:
        every = [k.setting for k in self.keys]
        return heading(next(k.setting for k in self.keys if compared(k.setting) == compared(setting)), every)

    def label_of(self, key: ResultKey) -> str:
        return row_label(key, key in self.twins)

    def section(self, setting: Setting) -> list[ResultKey]:
        return [k for k in self.keys if compared(k.setting) == setting]

    def groups(self) -> dict[str, list[ResultKey]]:
        """Each group's heading and its rows in page order. Only a group of two rows or more is one."""
        found: dict[Setting, list[ResultKey]] = {}
        for key in self.keys:
            found.setdefault(group_of(key.setting), []).append(key)
        every = list(found)
        return {heading(group, every): keys for group, keys in found.items() if len(keys) > 1}

    def group_label(self, key: ResultKey) -> str:
        """The row's label, then every knob of `PLAYED` off its default, as rows of one group may differ in them."""
        return ", ".join([self.label_of(key), *played(key.setting)])


def layout_of(averaged: pd.DataFrame, heads: pd.DataFrame, models: list[ModelRow] | None) -> Layout:
    keys = keys_in(scored(averaged))
    settings = sorted({compared(k.setting) for k in keys}, key=section_order)
    ordered = [k for s in settings for k in row_order([k for k in keys if compared(k.setting) == s], heads, models)]
    same = lambda a, b: compared(a.setting) == compared(b.setting) and (a.model, a.reasoning) == (b.model, b.reasoning)  # noqa: E731
    twins = frozenset(k for k in keys if sum(same(k, other) for other in keys) > 1)
    return Layout(ordered, settings, twins)
