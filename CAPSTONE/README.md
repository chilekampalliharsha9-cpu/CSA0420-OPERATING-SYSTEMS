# Virtual Memory and Page Replacement Simulator

A responsive Streamlit teaching application for exploring virtual-memory page replacement. It runs FIFO, LRU, and Optimal against the same page-reference string and frame count, shows a request-by-request frame trace, compares measured results, and exports CSV, PNG, and PDF reports.

## Features

- Manual comma- or space-separated references and seeded random generation.
- Configurable frame count, with input validation and duplicate-page/hit handling.
- FIFO, LRU, and Optimal Python implementations with per-step snapshots.
- Interactive trace inspection, performance metrics, and Matplotlib comparisons.
- CSV files for detailed traces and aggregate comparison, PNG charts, and a PDF summary.
- Standalone C++ implementations for academic demonstration.

## Project layout

```text
app.py
algorithms/       FIFO, LRU, Optimal, and shared metric validation
components/       Streamlit dashboard, trace, comparison, and charts
cpp/              Standalone C++17 implementations
reports/          PDF and CSV report generation
assets/style.css  Responsive application styling
tests/            Focused algorithm regression tests
```

## Run locally

Python 3.10 or newer is recommended.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). No external API, local absolute path, or paid service is required. The default example workload is `7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2` with three frames.

## Tests and expected example

Run the focused test suite:

```powershell
python -m unittest discover -s tests -v
```

For the default 13-reference example with 3 frames, expected page-fault counts are:

| Algorithm | Faults | Hits |
|---|---:|---:|
| FIFO | 10 | 3 |
| LRU | 9 | 4 |
| Optimal | 7 | 6 |

Rates are computed as faults or hits divided by total requests, multiplied by 100. Execution time is a measured Python runtime and may vary between runs and machines; it is not used to determine correctness.

## C++ examples

Each C++ file reads `N frame_count`, followed by exactly `N` page numbers. Compile with a C++17 compiler:

```powershell
g++ -std=c++17 -O2 cpp/fifo.cpp -o fifo
.\fifo
```

Use input:

```text
13 3
7 0 1 2 0 3 0 4 2 3 0 3 2
```

The result summary should match the Python table above. Compile `cpp/lru.cpp` or `cpp/optimal.cpp` in the same way to run the other algorithms. The C++ versions print the frame contents and HIT/FAULT outcome after each request.

## Deploy to Streamlit Community Cloud

1. Create a GitHub repository under your account.
2. From this project directory, initialize and push the project:

   ```powershell
   git init
   git add .
   git commit -m "Build virtual memory simulator"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
   git push -u origin main
   ```

   If the directory is already a Git repository, keep its existing history and configure the intended remote instead of reinitializing it.
3. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) with GitHub and select **Create app**.
4. Select the repository, `main` branch, and `app.py` as the main file path.
5. Deploy. Streamlit installs packages from `requirements.txt`. No secrets need to be configured.
6. Open the generated `*..streamlit.app` URL and test each navigation page, run, and report download. Check the layout at desktop and mobile viewport widths.

The public deployment URL is assigned by Streamlit after deployment; it cannot be claimed or verified from this source project alone.
