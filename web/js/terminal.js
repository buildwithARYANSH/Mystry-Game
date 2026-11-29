/**
 * SQL Detective — Interactive Forensic SQL Terminal Engine
 * Handles query execution, data table formatting, clue drawer, quick templates,
 * and the automated 5-minute teacher presentation mode.
 */

class SQLTerminal {
    constructor() {
        this.input = document.getElementById("sqlInput");
        this.runBtn = document.getElementById("runQueryBtn");
        this.clearBtn = document.getElementById("clearQueryBtn");
        this.tableSelect = document.getElementById("quickTableSelect");
        this.resultsContainer = document.getElementById("resultsContainer");
        this.resultsMeta = document.getElementById("resultsMeta");
        this.clueDrawer = document.getElementById("clueDrawer");
        this.clueCountBadge = document.getElementById("clueCountBadge");
        this.clueProgressBar = document.getElementById("clueProgressBar");
        this.demoModal = document.getElementById("demoModal");
        this.demoStepText = document.getElementById("demoStepText");
        this.demoExplanation = document.getElementById("demoExplanation");

        this.history = [];
        this.historyIndex = -1;
        this.demoSteps = [];
        this.currentDemoStep = 0;
        this.demoTimer = null;

        this.initEvents();
        this.loadClues();
        this.loadTables();
        this.loadDemoSteps();
    }

    initEvents() {
        if (this.runBtn) {
            this.runBtn.addEventListener("click", () => this.runQuery());
        }

        if (this.clearBtn) {
            this.clearBtn.addEventListener("click", () => {
                this.input.value = "";
                this.input.focus();
            });
        }

        // Ctrl+Enter to execute query
        if (this.input) {
            this.input.addEventListener("keydown", (e) => {
                sounds.playKey();
                if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
                    e.preventDefault();
                    this.runQuery();
                }
            });
        }

        // Quick template buttons
        document.querySelectorAll(".quick-query-btn").forEach(btn => {
            btn.addEventListener("click", (e) => {
                const query = btn.getAttribute("data-query");
                if (query) {
                    this.setQuery(query);
                    this.runQuery();
                }
            });
        });

        // Table select inspector
        if (this.tableSelect) {
            this.tableSelect.addEventListener("change", (e) => {
                const tableName = e.target.value;
                if (tableName) {
                    this.setQuery(`SELECT * FROM ${tableName} LIMIT 10;`);
                    this.runQuery();
                }
            });
        }

        // Toggle Clue Drawer
        const toggleClueBtn = document.getElementById("toggleCluesBtn");
        if (toggleClueBtn) {
            toggleClueBtn.addEventListener("click", () => {
                this.clueDrawer.classList.toggle("open");
            });
        }

        // Hint Button
        const hintBtn = document.getElementById("hintBtn");
        if (hintBtn) {
            hintBtn.addEventListener("click", () => this.fetchHint());
        }

        // Accuse Button
        const accuseBtn = document.getElementById("accuseBtn");
        if (accuseBtn) {
            accuseBtn.addEventListener("click", () => {
                window.accusationManager.show();
            });
        }

        // Demo Presentation Button
        const demoBtn = document.getElementById("demoBtn");
        if (demoBtn) {
            demoBtn.addEventListener("click", () => this.startDemoMode());
        }
    }

    setQuery(sql) {
        if (this.input) {
            this.input.value = sql.trim();
            this.input.focus();
        }
    }

    async runQuery() {
        const query = this.input.value.trim();
        if (!query) return;

        // Add to history
        this.history.push(query);
        this.historyIndex = this.history.length;

        this.resultsMeta.innerHTML = `<span class="executing-spinner">⚡ EXECUTING RELATIONAL QUERY...</span>`;

        try {
            const res = await fetch("/api/query", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ query: query })
            });
            const data = await res.json();

            if (data.success) {
                sounds.playQuerySuccess();
                this.renderResults(data);

                // Check if any new clues were unlocked
                if (data.new_clues && data.new_clues.length > 0) {
                    data.new_clues.forEach(clue => {
                        this.showClueUnlockPopup(clue);
                    });
                    this.loadClues(); // Refresh clue list
                }

                if (data.score) {
                    this.updateScoreBadge(data.score);
                }
            } else {
                sounds.playAlert();
                this.renderError(data.error);
            }
        } catch (err) {
            console.error("Query execution error:", err);
            this.renderError("Failed to reach database server. Please ensure server.py is running.");
        }
    }

    renderResults(data) {
        if (!data.is_select) {
            this.resultsMeta.innerHTML = `<span class="meta-success">✓ DML Statement Executed (${data.affected_rows} rows affected in ${data.exec_time_ms} ms)</span>`;
            this.resultsContainer.innerHTML = `
                <div class="dml-success-card">
                    <p>Database transaction committed successfully.</p>
                </div>
            `;
            return;
        }

        this.resultsMeta.innerHTML = `<span class="meta-success">✓ ${data.row_count} row(s) returned in <strong>${data.exec_time_ms} ms</strong></span>`;

        if (data.row_count === 0) {
            this.resultsContainer.innerHTML = `<div class="empty-results"><p>Query executed successfully, but returned 0 rows.</p></div>`;
            return;
        }

        let tableHtml = `<table class="results-table"><thead><tr>`;
        data.columns.forEach(col => {
            tableHtml += `<th>${this.escapeHtml(col)}</th>`;
        });
        tableHtml += `</tr></thead><tbody>`;

        data.rows.forEach((row, rIdx) => {
            tableHtml += `<tr>`;
            row.forEach(cell => {
                const str = String(cell);
                let cellClass = "";
                let displayVal = str;

                if (cell === null) {
                    displayVal = `<span class="cell-null">NULL</span>`;
                } else if (typeof cell === "number") {
                    cellClass = "cell-number";
                } else if (str.includes("23:44") || str.includes("admin_02") || str.includes("MISSING") || str.includes("CONNECTION_LOST") || str.includes("HVAC")) {
                    cellClass = "cell-highlight-suspicious";
                }

                tableHtml += `<td class="${cellClass}">${displayVal}</td>`;
            });
            tableHtml += `</tr>`;
        });

        tableHtml += `</tbody></table>`;
        this.resultsContainer.innerHTML = tableHtml;
    }

    renderError(errText) {
        this.resultsMeta.innerHTML = `<span class="meta-error">✗ SQL Syntax / Execution Error</span>`;
        this.resultsContainer.innerHTML = `
            <div class="sql-error-box">
                <span class="error-icon">⚠️</span>
                <div>
                    <strong>SQL Engine Error:</strong>
                    <pre>${this.escapeHtml(errText)}</pre>
                </div>
            </div>
        `;
    }

    showClueUnlockPopup(clue) {
        sounds.playClueUnlock();

        const toast = document.createElement("div");
        toast.className = "clue-toast";
        toast.innerHTML = `
            <div class="toast-header">
                <span class="toast-icon">🔓</span>
                <span class="toast-title">FORENSIC BREAKTHROUGH: ${this.escapeHtml(clue.id)}</span>
            </div>
            <h4 class="toast-headline">${this.escapeHtml(clue.title)}</h4>
            <p class="toast-desc">${this.escapeHtml(clue.desc)}</p>
        `;

        document.getElementById("toastContainer").appendChild(toast);

        setTimeout(() => {
            toast.classList.add("toast-fadeout");
            setTimeout(() => toast.remove(), 500);
        }, 6000);
    }

    async loadClues() {
        try {
            const res = await fetch("/api/clues");
            const data = await res.json();
            this.renderClueDrawer(data.clues);
            this.updateScoreBadge(data.score);
        } catch (e) {}
    }

    renderClueDrawer(clues) {
        const list = document.getElementById("clueList");
        if (!list) return;

        if (clues.length === 0) {
            list.innerHTML = `<p class="clue-empty">No clues discovered yet. Execute queries to establish timeline.</p>`;
            return;
        }

        list.innerHTML = clues.map(c => `
            <div class="clue-item">
                <div class="clue-item-header">
                    <span class="clue-id-badge">${c.id}</span>
                    <span class="clue-time">${c.discovered_at ? c.discovered_at.split(' ')[1] || c.discovered_at : ''}</span>
                </div>
                <h5 class="clue-item-title">${this.escapeHtml(c.title)}</h5>
                <p class="clue-item-desc">${this.escapeHtml(c.desc)}</p>
            </div>
        `).join("");
    }

    updateScoreBadge(score) {
        if (this.clueCountBadge) {
            this.clueCountBadge.textContent = `${score.unlocked} / ${score.total} CLUES (${score.percent}%)`;
        }
        if (this.clueProgressBar) {
            this.clueProgressBar.style.width = `${score.percent}%`;
        }
    }

    async loadTables() {
        try {
            const res = await fetch("/api/tables");
            const data = await res.json();
            if (this.tableSelect) {
                let options = `<option value="">-- Quick Table Inspector --</option>`;
                options += `<optgroup label="3NF Relational Tables">`;
                data.tables.forEach(t => {
                    options += `<option value="${t.name}">${t.name} (${t.rows} rows)</option>`;
                });
                options += `</optgroup><optgroup label="Forensic Views">`;
                data.views.forEach(v => {
                    options += `<option value="${v.name}">${v.name} (View)</option>`;
                });
                options += `</optgroup>`;
                this.tableSelect.innerHTML = options;
            }
        } catch (e) {}
    }

    async fetchHint() {
        sounds.playAlert();
        try {
            const res = await fetch("/api/hint");
            const data = await res.json();

            const hintBox = document.getElementById("hintModal");
            document.getElementById("hintStage").textContent = `STAGE ${data.stage}: ${data.title.toUpperCase()}`;
            document.getElementById("hintText").textContent = data.hint;
            document.getElementById("hintQuery").textContent = data.suggested_query;

            document.getElementById("hintUseQueryBtn").onclick = () => {
                this.setQuery(data.suggested_query);
                this.runQuery();
                if (data.target_room && window.campusGame) {
                    window.campusGame.teleportToRoom(data.target_room);
                }
                hintBox.classList.add("hidden");
            };

            hintBox.classList.remove("hidden");
        } catch (e) {}
    }

    async loadDemoSteps() {
        try {
            const res = await fetch("/api/demo_steps");
            const data = await res.json();
            this.demoSteps = data.steps;
        } catch (e) {}
    }

    startDemoMode() {
        sounds.playAlert();
        this.currentDemoStep = 0;
        this.demoModal.classList.remove("hidden");
        this.executeDemoStep(0);
    }

    executeDemoStep(stepIdx) {
        if (!this.demoSteps || stepIdx >= this.demoSteps.length) {
            // Finished all steps -> Open accusation / certificate!
            this.demoModal.classList.add("hidden");
            window.accusationManager.show();
            return;
        }

        const step = this.demoSteps[stepIdx];
        this.demoStepText.textContent = `[${step.time_marker}] ${step.title}`;
        this.demoExplanation.textContent = step.explanation;

        // Auto-teleport game camera to the room
        if (step.target_room && window.campusGame) {
            window.campusGame.teleportToRoom(step.target_room);
        }

        // Type query in terminal and run
        this.setQuery(step.query);
        this.runQuery();

        document.getElementById("demoNextBtn").onclick = () => {
            this.executeDemoStep(stepIdx + 1);
        };

        document.getElementById("demoCloseBtn").onclick = () => {
            this.demoModal.classList.add("hidden");
        };
    }

    escapeHtml(text) {
        if (!text) return "";
        return String(text)
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }
}

window.terminal = new SQLTerminal();
