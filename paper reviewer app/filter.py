from flask import Flask, render_template_string, request, redirect
import pandas as pd
import os

app = Flask(__name__)

CSV_PATH = "filtered_papers.csv"



def load_data():
    df = pd.read_csv(CSV_PATH)
    df.drop(columns=[col for col in df.columns if "Category" in col])
    df = df.drop(columns=[col for col in df.columns if "Unnamed" in col])

    if "Include?" not in df.columns:
        df["Include?"] = ""

    df["Include?"] = df["Include?"].fillna("")

    return df

def save_data(df):
    df.to_csv(CSV_PATH, index=False)

def get_next_index(df):
    unreviewed = df[df["Include?"] == ""]
    return unreviewed.index[0] if not unreviewed.empty else None

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Paper Reviewer</title>
    <style>
        body {
            font-family: Arial;
            background: #f5f5f5;
            display: flex;
            justify-content: center;
            align-items: center;
            height: 100vh;
            margin: 0;
        }

        .phone {
            width: 400px;
            height: 80vh;
            background: white;
            border-radius: 20px;
            box-shadow: 0 8px 30px rgba(0,0,0,0.2);
            padding: 20px;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
        }

        .title {
            font-size: 18px;
            font-weight: bold;
        }

        .meta {
            color: gray;
            margin-top: 5px;
            font-size: 14px;
        }

        .abstract {
            margin-top: 15px;
            white-space: pre-wrap;
            font-size: 14px;
            line-height: 1.5;
        }

        .buttons {
            margin-top: auto;
            display: flex;
            justify-content: space-between;
        }

        button {
            flex: 1;
            padding: 10px;
            margin: 5px;
            border: none;
            border-radius: 10px;
            cursor: pointer;
            font-size: 14px;
        }

        .yes { background: #4CAF50; color: white; }
        .no { background: #f44336; color: white; }
        .undo { background: #ccc; }

        .progress {
            text-align: center;
            margin-top: 10px;
            font-size: 12px;
            color: gray;
        }
    </style>
</head>
<body tabindex="0">

<div class="phone">
    {% if has_row %}
        <div class="title">{{ row["Title"] }}</div>
        <div class="meta">{{ row["Venue"] }} ({{ row["Year"] }})</div>
        <div class="abstract">{{ row["Abstract"] }}</div>

        <form method="post">
            <div class="buttons">
                <button class="no" name="decision" value="No">← Reject</button>
                <button class="yes" name="decision" value="Yes">Accept →</button>
                <button class="undo" name="decision" value="Undo">Undo</button>
            </div>
        </form>

        <div class="progress">{{ idx+1 }} / {{ total }}</div>
        <div class="progress">
    Accepted: {{ accepted }} | Rejected: {{ rejected }}
</div>
    {% else %}
        <h2 style="text-align:center;">All done 🎉</h2>
    {% endif %}

</div>
<script>
document.addEventListener("keydown", function(e) {
    // prevent scrolling with arrow keys
    if (["ArrowLeft", "ArrowRight"].includes(e.key)) {
        e.preventDefault();
    }

    if (e.key === "ArrowRight") {
        document.querySelector('button[value="Yes"]').click();
    }
    if (e.key === "ArrowLeft") {
        document.querySelector('button[value="No"]').click();
    }
    if (e.key === "u") {
        document.querySelector('button[value="Undo"]').click();
    }
});
</script>
</body>
</html>
"""

history = []

@app.route("/", methods=["GET", "POST"])
def index():
    global history
    df = load_data()
    idx = get_next_index(df)

    if request.method == "POST":
        decision = request.form["decision"]

        if decision == "Undo" and history:
            last = history.pop()
            df.at[last, "Include?"] = ""
        elif idx is not None:
            history.append(idx)
            df.at[idx, "Include?"] = decision
        save_data(df)
        return redirect("/")
    
    accepted = (df["Include?"] == "Yes").sum()
    rejected = (df["Include?"] == "No").sum()
    if idx is None:
        accepted = (df["Include?"] == "Yes").sum()
        rejected = (df["Include?"] == "No").sum()
        return render_template_string(HTML, row=None, accepted=accepted, rejected=rejected)
    
    return render_template_string(
        HTML,
        row=df.iloc[idx] if idx is not None else None,
        has_row=(idx is not None),
        idx=idx,
        total=len(df),
        accepted =accepted,
        rejected =rejected
    )

if __name__ == "__main__":
    app.run(debug=True, port=8080)