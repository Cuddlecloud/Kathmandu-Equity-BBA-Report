"""Audit response coverage and measurement before estimating associations."""

from pathlib import Path
import pandas as pd

# One-based positions in the form. Each label is paired with the original wording.
BLOCKS = {
    "FL": ("Perceived financial literacy", 18, 21),
    "RT": ("Risk tolerance", 22, 26),
    "HB": ("Herding behaviour", 27, 31),
    "OC": ("Overconfidence indicators", 32, 36),
    "SM": ("Social media influence", 37, 41),
    "SE": ("Financial self-efficacy", 42, 46),
    "DP": ("Reported investment practices", 47, 51),
}
SCALES = {
    "FL": [18, 19, 20, 21],
    "RT": [22, 23, 25],
    "HB": [27, 28, 29, 30],
    "SM": [37, 39],
    "SE": [42, 43, 44, 45, 46],
    "DP": [47, 48, 49, 50, 51],
}
INDIVIDUAL = {
    24: "Financial circumstances when setting risk",
    26: "Capacity to absorb a loss",
    31: "Independent verification",
    32: "Comparative prediction confidence",
    33: "Reliance on judgement without checks",
    34: "Confidence after a profitable investment",
    35: "Perceived decision accuracy",
    36: "Recognition of uncertainty",
    38: "Discovery of investment opportunities",
    40: "Verification of online claims",
    41: "Urgency after online discussion",
}


def reliability(frame):
    """Raw Cronbach alpha over complete responses to the specified items."""
    k = frame.shape[1]
    return k / (k - 1) * (1 - frame.var().sum() / frame.sum(axis=1).var())


def write_rows(folder: Path, name: str, rows):
    pd.DataFrame(rows).to_csv(folder / (name + ".csv"), index=False)


def audit_survey(headers, respondents, restricted, public, score):
    # Keep the same shuffled row order as items_data.csv. Publish aggregates only.
    data = pd.DataFrame(
        {i: [score(row[i - 1]) or None for row in respondents] for i in range(18, 52)},
        dtype=float,
    )
    if not data.stack().dropna().between(1, 5).all():
        raise ValueError("Unexpected response category")
    labels = {}
    instrument = []
    summaries = []
    codes = pd.DataFrame(index=data.index)
    for code, (label, start, end) in BLOCKS.items():
        group = list(range(start, end + 1))
        selected = SCALES.get(code, [])
        for j, pos in enumerate(group, 1):
            labels[pos] = f"{code}{j}"
            wording = headers[pos - 1].rsplit("[", 1)[-1].strip().rstrip("]").strip()
            instrument.append(
                {
                    "column": pos,
                    "item": labels[pos],
                    "block": label,
                    "wording": wording,
                    "valid": data[pos].count(),
                    "missing": data[pos].isna().sum(),
                    "score": code if pos in selected else None,
                    "use": "Direct scoring" if pos in selected else INDIVIDUAL[pos],
                }
            )
        row = dict(
            code=code,
            block=label,
            block_items=len(group),
            complete_block=len(data[group].dropna()),
            missing_cells=int(data[group].isna().sum().sum()),
            score_items=len(selected),
        )
        if selected:
            valid = data[selected].dropna()
            codes[code] = valid.mean(axis=1).reindex(data.index)
            row.update(complete_score=len(valid), alpha=round(reliability(valid), 6))
        summaries.append(row)
    if set(INDIVIDUAL) != set(data.columns) - {
        i for group in SCALES.values() for i in group
    }:
        raise ValueError("Every item requires one scoring decision")
    # Keep two candidate confidence items separate after a diagnostic comparison.
    confidence = data[[32, 35]].dropna()
    write_rows(
        public,
        "audit_confidence",
        [
            dict(
                first="OC1",
                second="OC4",
                complete=len(confidence),
                interitem_r=round(confidence.corr().iloc[0, 1], 6),
                alpha=round(reliability(confidence), 6),
                decision="Report individually. No observed accuracy benchmark.",
            )
        ],
    )
    write_rows(public, "audit_items", instrument)
    write_rows(public, "audit_scales", summaries)
    private_data = pd.concat([data.rename(columns=labels), codes], axis=1)
    private_data.insert(0, "cid", range(1, len(data) + 1))
    private_data.to_csv(restricted / "bba_scores.csv", index=False)
    coverage = []

    def add(label, n):
        coverage.append(dict(measure=label, available=n, unavailable=len(data) - n))

    add("Eligible respondents", len(data))
    add("All 34 statements", len(data.dropna()))
    add("All six retained scores including the outcome", len(codes.dropna()))
    add("Joint model FL SE DP", len(codes[["FL", "SE", "DP"]].dropna()))
    add("Matched items SE3 DP3", len(data[[44, 49]].dropna()))
    for predictor in ("FL", "SE", "RT", "HB", "SM"):
        add(predictor + " with DP", len(codes[[predictor, "DP"]].dropna()))
    for pos, name in [
        (8, "Source of funds"),
        (15, "Investment amount"),
        (16, "Information sources"),
        (17, "Investment objective"),
    ]:
        add(name, sum(bool(row[pos - 1]) for row in respondents))
    write_rows(public, "audit_coverage", coverage)
    same_rating = data.nunique(axis=1).eq(1)
    amount_flag = pd.Series([r[14] == "not yet invested" for r in respondents])
    write_rows(
        public,
        "audit_quality",
        [
            {"indicator": "Answered cells", "count": int(data.count().sum())},
            {"indicator": "Blank cells", "count": int(data.isna().sum().sum())},
            {
                "indicator": "Identical answers across observed items",
                "count": int(same_rating.sum()),
            },
            {
                "indicator": "Conflict with optional amount response",
                "count": int(amount_flag.sum()),
            },
            {
                "indicator": "Respondents with either flag",
                "count": int((same_rating | amount_flag).sum()),
            },
        ],
    )
    print(f"Audited {len(instrument)} items for {len(respondents)} respondents.")
