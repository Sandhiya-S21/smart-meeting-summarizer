# MeetBrief – Smart Meeting Summarizer

A beginner-friendly Flask application that converts meeting transcripts into:
- An extractive summary
- Potential action items
- Key discussion points
- A saved meeting history
- A downloadable CSV report

## Technology
- Python and Flask
- SQLite
- HTML and CSS
- Basic NLP-style text processing (sentence scoring and keyword frequency)

## Run locally

1. Install Python 3.10 or later.
2. Open a terminal in this project folder.
3. Create and activate a virtual environment (recommended):

   **Windows**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

5. Start the application:
   ```bash
   python app.py
   ```

6. Open `http://127.0.0.1:5000` in your browser.

The SQLite database file `meetings.db` is created automatically when the app starts.

# Sample Files

This folder shows how MeetBrief works, using a made-up meeting.

| File | Description |
|------|-------------|
| `sample-transcript.txt` | Example meeting transcript to paste into the app |
| `home.png` | Screenshot of the input form |
|`summary.png` |Screenshot of meeting summary ||
| `result.png` | Screenshot of the summary, action items and key points |
| `original.png` | Screenshot of original transcript |
| `history.png` | Screenshot of the saved meetings page |

## How to try it

1. Run the app with `python app.py`.
2. Open `http://127.0.0.1:5000` in your browser.
3. Enter the title **College Event Website Review**.
4. Paste the text from `sample-transcript.txt`.
5. Click **Generate summary**.

All names and details in these samples are fictional.

## How it works
The summarizer ranks sentences using the frequency of meaningful words and selects the highest-scoring sentences. Action items are detected using task-related phrases such as "will", "need to", "follow up", and "prepare".

This is a lightweight extractive baseline, not a generative AI model. It does not understand context perfectly. Review generated summaries and action items before relying on them.

## Future improvements
- Add user login and meeting ownership.
- Support PDF and DOCX transcript uploads.
- Add speaker names and timestamps.
- Add editable action items, assignees and due dates.
- Integrate a trained NLP summarization model.
- Add tests and deploy the app.
