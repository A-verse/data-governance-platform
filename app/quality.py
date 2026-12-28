import pandas as pd

def profile_csv(file_obj):
    df = pd.read_csv(file_obj)
    issues = []

    for column in df.columns:
        missing = int(df[column].isna().sum())
        if missing:
            issues.append({
                "rule": "completeness",
                "column_name": str(column),
                "issue_count": missing,
                "details": f"{missing} missing value(s) detected."
            })

    duplicate_count = int(df.duplicated().sum())
    if duplicate_count:
        issues.append({
            "rule": "uniqueness",
            "column_name": "*",
            "issue_count": duplicate_count,
            "details": f"{duplicate_count} duplicate row(s) detected."
        })

    if "email" in [str(c).lower() for c in df.columns]:
        email_col = next(c for c in df.columns if str(c).lower() == "email")
        values = df[email_col].dropna().astype(str)
        invalid = int((~values.str.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")).sum())
        if invalid:
            issues.append({
                "rule": "validity",
                "column_name": str(email_col),
                "issue_count": invalid,
                "details": f"{invalid} invalid email value(s) detected."
            })

    total_cells = max(int(df.shape[0] * df.shape[1]), 1)
    missing_cells = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    invalid_emails = sum(i["issue_count"] for i in issues if i["rule"] == "validity")
    penalty = min(missing_cells + duplicate_rows + invalid_emails, total_cells)
    score = round(max(0.0, 100.0 * (1 - penalty / total_cells)), 2)

    return {
        "row_count": int(len(df)),
        "columns": [str(c) for c in df.columns],
        "issues": issues,
        "quality_score": score
    }
