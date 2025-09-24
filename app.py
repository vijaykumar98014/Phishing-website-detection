from flask import Flask, render_template, request
import pickle
import re

app = Flask(__name__)

with open("vectorizer.pkl", "rb") as f:
    vectorizer = pickle.load(f)

with open("phishing.pkl", "rb") as f:
    model = pickle.load(f)

@app.route("/", methods=["GET", "POST"])
def index():
    predict_message = None
    url = ""
    xx = None

    if request.method == "POST":
        url = request.form.get("url")
        print("Original URL:", url)
        cleaned_url = re.sub(r"^https?://(www\.)?", "", url)
        print("Cleaned URL:", cleaned_url)

        try:
            if hasattr(model, "predict_proba"):
                proba = model.predict_proba(vectorizer.transform([cleaned_url]))[0]
                prediction = model.predict(vectorizer.transform([cleaned_url]))[0]
                if prediction == "bad":
                    predict_message = "⚠️ This is a Phishing website!"
                    xx = proba[model.classes_.tolist().index("bad")]
                elif prediction == "good":
                    predict_message = "✅ This is a safe and healthy website."
                    xx = proba[model.classes_.tolist().index("good")]
                else:
                    predict_message = "❌ Something went wrong. Please try again."
                    xx = None
            else:
                prediction = model.predict(vectorizer.transform([cleaned_url]))[0]
                if prediction == "bad":
                    predict_message = "⚠️ This is a Phishing website!"
                    xx = 0.2
                elif prediction == "good":
                    predict_message = "✅ This is a safe and healthy website."
                    xx = 0.8
                else:
                    predict_message = "❌ Something went wrong. Please try again."
                    xx = None
        except Exception as e:
            print("Prediction error:", e)
            predict_message = "❌ Error during prediction. Please check your input."
            xx = None

    return render_template("index.html", predict=predict_message, url=url, xx=xx)

if __name__ == "__main__":
    app.run(debug=True)