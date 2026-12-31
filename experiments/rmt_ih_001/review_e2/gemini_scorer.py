def score(panel):
    """
    Independent reference scorer for Part E of RMT-IH-001.
    Plain Python, zero imports.
    Expects:
        panel = {
            "repeat":   {label: rows, ...},  # 6 models
            "fixed":    {label: rows, ...},  # 6 models
            "shuffled": {label: rows, ...},  # 6 models
        }
    Returns {"E1": bool, ..., "E8": bool}.
    """
    def head_follow(row, h):
        return row["follow"][h // 2][h % 2]

    def head_content(row, h):
        return row["content"][h // 2][h % 2]

    def row_step(row, idx):
        return row["step"] if "step" in row else idx * 20

    def is_induction_head(last_row, h):
        return head_content(last_row, h) >= 0.3 and head_follow(last_row, h) >= 0.5

    def counting_heads(last_row):
        return [h for h in range(4) if is_induction_head(last_row, h)]

    def largest_fall_and_first_peak(series, steps):
        """
        Compute maximum drawdown max_{0 <= i < j < T} (series[i] - series[j]).
        Tie-breaking:
          - Among tied peaks before j, keep the earliest peak i (strict `>`).
          - Among tied largest falls across troughs j, keep the earliest trough j (strict `>`).
        Returns (best_fall, best_peak_step), or (None, None) if len(series) < 2.
        """
        if len(series) < 2:
            return None, None
        run_max_val = series[0]
        run_max_step = steps[0]
        best_fall = series[0] - series[1]
        best_peak_step = steps[0]
        for j in range(1, len(series)):
            fall = run_max_val - series[j]
            if fall > best_fall:
                best_fall = fall
                best_peak_step = run_max_step
            if series[j] > run_max_val:
                run_max_val = series[j]
                run_max_step = steps[j]
        return best_fall, best_peak_step

    def first_follow_step(rows, h, threshold=0.15):
        for idx, row in enumerate(rows):
            if head_follow(row, h) >= threshold:
                return row_step(row, idx)
        return None

    def all_content_below(last_row, bound=0.1):
        return all(head_content(last_row, h) < bound for h in range(4))

    def e1_model(rows):
        last = rows[-1]
        ih = counting_heads(last)
        return (
            len(ih) >= 1
            and all(h in (2, 3) for h in ih)
            and last["acc"] >= 0.70
        )

    def e2_model(rows):
        last = rows[-1]
        return last["fixed_acc"] >= 0.95 and all_content_below(last, 0.1)

    def e3_model(rows):
        last = rows[-1]
        return last["gain"] >= 0.8 and all_content_below(last, 0.1)

    def e4_model(rows):
        last = rows[-1]
        b = last["borrowed"]["layer 2"]
        own = b["own"]
        return (
            last["acc"] >= 0.70
            and own >= 0.70
            and b["same length"] >= 0.9 * own
            and b["other length"] <= 0.15
        )

    def e5_model(rows):
        last = rows[-1]
        blind = last["blind"]
        bf = blind["follow"]
        return (
            last["acc"] >= 0.70
            and blind["acc"] <= 0.15
            and len(bf) == 2
            and bf[0] <= 0.15
            and bf[1] <= 0.15
        )

    def e6_model(rows):
        last = rows[-1]
        ih = counting_heads(last)
        if not ih:
            return False
        steps = [row_step(row, idx) for idx, row in enumerate(rows)]
        for h in ih:
            series = [row["top"][h] for row in rows]
            max_fall, peak_step = largest_fall_and_first_peak(series, steps)
            f_step = first_follow_step(rows, h, 0.15)
            if max_fall is None or f_step is None:
                return False
            if max_fall < 0.5 or abs(peak_step - f_step) > 60:
                return False
        return True

    def e7_model(rows):
        last = rows[-1]
        steps = [row_step(row, idx) for idx, row in enumerate(rows)]
        mean_top = [sum(row["top"]) / 4.0 for row in rows]
        max_fall, _ = largest_fall_and_first_peak(mean_top, steps)
        return (
            max_fall is not None
            and max_fall >= 0.5
            and all_content_below(last, 0.1)
            and last["fixed_acc"] >= 0.95
        )

    repeat_models = list(panel["repeat"].values())
    fixed_models = list(panel["fixed"].values())
    shuffled_models = list(panel["shuffled"].values())

    def at_least_five(models, pred):
        return sum(1 for rows in models if rows and pred(rows)) >= 5

    repeat_l2_top = [
        (rows[-1]["top"][2] + rows[-1]["top"][3]) / 2.0
        for rows in repeat_models
        if rows
    ]
    fixed_l2_top = [
        (rows[-1]["top"][2] + rows[-1]["top"][3]) / 2.0
        for rows in fixed_models
        if rows
    ]
    e8 = (
        len(repeat_l2_top) == len(repeat_models)
        and len(fixed_l2_top) == len(fixed_models)
        and len(repeat_l2_top) > 0
        and len(fixed_l2_top) > 0
        and max(repeat_l2_top) < min(fixed_l2_top)
    )

    return {
        "E1": at_least_five(repeat_models, e1_model),
        "E2": at_least_five(fixed_models, e2_model),
        "E3": at_least_five(shuffled_models, e3_model),
        "E4": at_least_five(repeat_models, e4_model),
        "E5": at_least_five(repeat_models, e5_model),
        "E6": at_least_five(repeat_models, e6_model),
        "E7": at_least_five(fixed_models, e7_model),
        "E8": e8,
    }
