import tkinter as tk
from tkinter import ttk, messagebox

from game.board import Board
from solver.pipeline import solve_snapshot


class MinesweeperApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Minesweeper Linear Solver")
        self.rows, self.cols, self.mines = 16, 16, 40
        self.board = Board(self.rows, self.cols, self.mines)
        self.buttons = []
        self._build_ui()
        self._draw_board()

    def _build_ui(self):
        outer = ttk.Frame(self, padding=12)
        outer.grid(row=0, column=0, sticky="nsew")

        ttk.Label(outer, text="Minesweeper Linear Solver",
                  font=("Arial", 16, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 10)
        )

        game_frame = ttk.LabelFrame(outer, text="Game Board", padding=8)
        game_frame.grid(row=1, column=0, padx=(0, 10), sticky="n")
        self.game_frame = game_frame
        self._create_board_buttons()

        side = ttk.Frame(outer)
        side.grid(row=1, column=1, sticky="n")

        settings = ttk.LabelFrame(side, text="Board Settings", padding=8)
        settings.grid(row=0, column=0, sticky="ew")
        self.rows_var = tk.IntVar(value=self.rows)
        self.cols_var = tk.IntVar(value=self.cols)
        self.mines_var = tk.IntVar(value=self.mines)
        for row, label, variable in (
            (0, "Baris", self.rows_var),
            (1, "Kolom", self.cols_var),
            (2, "Jumlah mine", self.mines_var),
        ):
            ttk.Label(settings, text=label).grid(row=row, column=0, sticky="w")
            maximum = 16 if label == "Baris" else (30 if label == "Kolom" else 99)
            ttk.Spinbox(settings, from_=5 if label != "Jumlah mine" else 1,
                        to=maximum, width=7, textvariable=variable).grid(
                row=row, column=1, padx=(8, 0), pady=2
            )
        ttk.Button(settings, text="Terapkan & New Game",
                   command=self._apply_settings).grid(
            row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0)
        )

        controls = ttk.LabelFrame(side, text="Controls", padding=8)
        controls.grid(row=1, column=0, pady=(8, 0), sticky="ew")
        ttk.Button(controls, text="Analyze", command=self._analyze).grid(
            row=0, column=0, sticky="ew", pady=2
        )
        ttk.Button(controls, text="New Game", command=self._new_game).grid(
            row=1, column=0, sticky="ew", pady=2
        )
        ttk.Label(
            controls,
            text="Klik kiri: buka / chord\nKlik kanan: pasang atau hapus flag\nKoordinat Kartesius: X ke kanan, Y ke atas; titik asal di kiri-bawah.\nSolver hanya membaca informasi terlihat.",
            wraplength=220, justify="left"
        ).grid(row=2, column=0, pady=(8, 0), sticky="w")

        result_frame = ttk.LabelFrame(side, text="Mathematical Analysis", padding=8)
        result_frame.grid(row=2, column=0, pady=(10, 0), sticky="nsew")
        self.output = tk.Text(result_frame, width=48, height=25, wrap="word",
                              font=("Courier New", 9))
        scrollbar = ttk.Scrollbar(result_frame, command=self.output.yview)
        self.output.configure(yscrollcommand=scrollbar.set)
        self.output.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._set_output("Buka beberapa kotak, lalu tekan Analyze.\n")

        self.status = ttk.Label(outer, text="Klik kiri untuk membuka petak; klik kanan untuk flag.")
        self.status.grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

    def _create_board_buttons(self):
        for child in self.game_frame.winfo_children():
            child.destroy()
        self.buttons = []
        # Tampilan kartesius: titik asal (0, 0) berada di kiri-bawah papan.
        # X bertambah ke kanan; Y bertambah ke atas. Koordinat petak dimulai dari 1.
        ttk.Label(self.game_frame, text="Y ↑", width=4, anchor="center").grid(
            row=0, column=0, padx=(0, 2)
        )
        for c in range(self.cols):
            ttk.Label(self.game_frame, text=str(c + 1), width=3, anchor="center").grid(
                row=self.rows + 1, column=c + 1, padx=1, pady=(2, 0)
            )
        ttk.Label(self.game_frame, text="X →", width=4, anchor="center").grid(
            row=self.rows + 1, column=self.cols + 1, padx=(2, 0)
        )

        for r in range(self.rows):
            y = self.rows - r
            ttk.Label(self.game_frame, text=str(y), width=3, anchor="center").grid(
                row=r + 1, column=0, padx=(0, 2)
            )
            row_buttons = []
            for c in range(self.cols):
                button = tk.Button(
                    self.game_frame, text="", width=2, height=1,
                    padx=0, pady=0, bd=2, relief="raised",
                    highlightthickness=0, font=("Arial", 10, "bold"),
                    bg="#c0c0c0", activebackground="#d4d0c8",
                    command=lambda rr=r, cc=c: self._reveal(rr, cc)
                )
                button.grid(row=r + 1, column=c + 1, padx=1, pady=1,
                            ipadx=2, ipady=2, sticky="nsew")
                button.bind("<Button-3>", lambda event, rr=r, cc=c: self._flag(rr, cc))
                row_buttons.append(button)
            self.buttons.append(row_buttons)

    def _draw_board(self):
        # Palet klasik Minesweeper: tile tertutup abu-abu timbul,
        # tile terbuka abu-abu muda, angka berwarna, mine hitam/merah jika meledak.
        for r in range(self.rows):
            for c in range(self.cols):
                btn = self.buttons[r][c]
                if self.board.visible[r][c]:
                    value = self.board.solution[r][c]
                    if value == -1:
                        btn.configure(
                            text="●", relief="sunken", state="disabled",
                            fg="#000000", disabledforeground="#000000",
                            bg="#ff3333" if (r, c) in self.board.revealed_mines else "#c0c0c0"
                        )
                    else:
                        btn.configure(
                            text="" if value == 0 else str(value),
                            relief="sunken", state="normal" if not self.board.game_over else "disabled",
                            disabledforeground=self._number_color(value),
                            fg=self._number_color(value), bg="#d3d3d3",
                            activebackground="#d3d3d3"
                        )
                elif self.board.flags[r][c]:
                    btn.configure(
                        text="⚑", relief="raised", state="normal",
                        fg="#d00000", bg="#c0c0c0", activebackground="#d4d0c8"
                    )
                else:
                    btn.configure(
                        text="", relief="raised",
                        state="disabled" if self.board.game_over else "normal",
                        fg="#000000", bg="#c0c0c0", activebackground="#d4d0c8"
                    )

        if self.board.game_over and self.board.solution is not None:
            for r in range(self.rows):
                for c in range(self.cols):
                    if self.board.solution[r][c] == -1:
                        self.buttons[r][c].configure(
                            text="●", state="disabled",
                            disabledforeground="#000000", bg="#c0c0c0"
                        )

    @staticmethod
    def _number_color(value):
        return {
            1: "blue", 2: "green", 3: "red", 4: "navy",
            5: "brown", 6: "teal", 7: "black", 8: "gray"
        }.get(value, "black")

    def _reveal(self, row, col):
        result = self.board.reveal(row, col)
        self._draw_board()
        if result == "mine":
            self.status.configure(text="Kamu membuka ranjau. Game selesai.")
            messagebox.showinfo("Game Over", "Kamu membuka ranjau.")
        elif result == "won":
            self.status.configure(text="Selamat, semua petak aman telah dibuka!")
            messagebox.showinfo("Menang", "Kamu berhasil menyelesaikan permainan!")
        elif result == "chord_mismatch":
            self.status.configure(text="Chording tidak dilakukan: jumlah flag belum sama dengan angka.")
        elif result == "flagged":
            self.status.configure(text="Petak memiliki flag. Hapus flag untuk membukanya.")
        else:
            self.status.configure(text="Petak diproses. Gunakan Analyze untuk menjalankan solver.")

    def _flag(self, row, col):
        if self.board.toggle_flag(row, col):
            self.status.configure(text=f"Flag dipasang pada koordinat (x={col + 1}, y={self.rows - row}).")
        else:
            self.status.configure(text=f"Flag dihapus dari koordinat (x={col + 1}, y={self.rows - row}).")
        self._draw_board()
        return "break"

    def _apply_settings(self):
        try:
            rows = int(self.rows_var.get())
            cols = int(self.cols_var.get())
            mines = int(self.mines_var.get())
            if not (5 <= rows <= 16 and 5 <= cols <= 30):
                raise ValueError("Baris harus 5-16 dan kolom harus 5-30.")
            # Batas kepadatan mengacu pada mode Expert klasik: 99 mine / 480 petak.
            classic_max = min(99, (rows * cols * 99) // 480)
            if not (1 <= mines <= classic_max):
                raise ValueError(
                    f"Jumlah mine harus antara 1 dan {classic_max}. "
                    "Batas mengikuti kepadatan Expert klasik (99/480)."
                )
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Pengaturan tidak valid", str(exc))
            return
        self.rows, self.cols, self.mines = rows, cols, mines
        self.board = Board(rows, cols, mines)
        self._create_board_buttons()
        self._draw_board()
        self._set_output("")
        self.status.configure(text=f"Papan {rows}x{cols}, {mines} mine. Klik untuk memulai.")

    def _new_game(self):
        self.board = Board(self.rows, self.cols, self.mines)
        self._draw_board()
        self._set_output("Permainan baru dibuat. Mine belum ditempatkan.\n")
        self.status.configure(text="Klik pertama akan memulai generasi mine.")

    def _set_output(self, text):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("end", text)
        self.output.configure(state="disabled")

    @staticmethod
    def _format_matrix(matrix):
        if not matrix:
            return "(kosong)"
        return "\n".join(
            f"{'  '.join(str(v) for v in row[:-1])} | {row[-1]}"
            for row in matrix
        )

    def _analyze(self):
        if self.board.solution is None:
            self._set_output("Mine belum ditempatkan. Buka satu petak terlebih dahulu.\n")
            return

        result = solve_snapshot(self.board.visible_snapshot())
        lines = ["=== BOARD ANALYSIS ===", ""]
        if not result["variables"]:
            lines.extend([
                "Belum ada kotak frontier yang dapat dianalisis.",
                "Buka kotak bernomor yang memiliki tetangga tertutup."
            ])
            self._set_output("\n".join(lines))
            return

        lines.append("VARIABLE MAPPING (Kartesius: x ke kanan, y ke atas; tile mulai dari 1)")
        for i, coord in enumerate(result["variables"]):
            lines.append(f"x{i+1} = (x={coord[1] + 1}, y={self.rows - coord[0]})")
        lines.extend(["", "GENERATED EQUATIONS"])
        lines.extend(result["equations"] or ["(tidak ada)"])
        lines.extend(["", "AUGMENTED MATRIX", self._format_matrix(result["matrix"])])
        lines.extend(["", "ROW OPERATIONS"])
        lines.extend(result["operations"] or ["Tidak ada operasi."])
        lines.extend(["", "RREF", self._format_matrix(result["rref"])])
        lines.extend(["", "CLASSIFICATION", f"Status: {result['status']}"])
        status = result["status"]
        if status == "too_many_free_variables":
            lines.append(f"Variabel bebas: {result.get('free_count')}")
            lines.append("Batas enumerasi versi ini adalah 20 variabel bebas.")
        elif status in ("no_binary_solution", "inconsistent"):
            lines.append("Sistem tidak memiliki solusi yang memenuhi batasan biner.")
        elif status == "no_frontier":
            lines.append("Tidak ada variabel yang dapat dianalisis.")
        else:
            for i, coord in enumerate(result["variables"]):
                category = result["classes"].get(i, "unknown")
                label = {"safe": "SAFE", "mine": "MINE", "unknown": "UNKNOWN"}[category]
                lines.append(f"x{i+1} (x={coord[1] + 1}, y={self.rows - coord[0]}): {label}")
            lines.append(f"Jumlah solusi biner valid: {len(result['solutions'])}")
            safe = [result["variables"][i] for i, value in result["classes"].items()
                    if value == "safe"]
            mines = [result["variables"][i] for i, value in result["classes"].items()
                     if value == "mine"]
            lines.extend(["", "RECOMMENDATION"])
            safe_xy = [(c + 1, self.rows - r) for r, c in safe]
            mines_xy = [(c + 1, self.rows - r) for r, c in mines]
            lines.append(f"Kotak pasti aman (x, y): {safe_xy or 'tidak ada'}")
            lines.append(f"Kotak pasti ranjau (x, y): {mines_xy or 'tidak ada'}")
        self._set_output("\n".join(lines))
