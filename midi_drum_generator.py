"""
MIDI Drum Generator
Generates MIDI drum patterns for import into Reaper or other DAWs.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import random

try:
    import mido
    from mido import MidiFile, MidiTrack, Message, MetaMessage
except ImportError:
    mido = None


# General MIDI Drum Map (Channel 10)
DRUM_MAP = {
    'kick': 36,        # C1 - Bass Drum 1
    'snare': 38,       # D1 - Acoustic Snare
    'sidestick': 37,   # C#1 - Side Stick
    'clap': 39,        # D#1 - Hand Clap
    'closed_hh': 42,   # F#1 - Closed Hi-Hat
    'open_hh': 46,     # A#1 - Open Hi-Hat
    'pedal_hh': 44,    # G#1 - Pedal Hi-Hat
    'ride': 51,        # D#2 - Ride Cymbal
    'ride_bell': 53,   # F2 - Ride Bell
    'crash': 49,       # C#2 - Crash Cymbal 1
    'tom_low': 45,     # A1 - Low Tom
    'tom_mid': 47,     # B1 - Mid Tom
    'tom_high': 50,    # D2 - High Tom
}

# Ticks per beat (quarter note)
TICKS_PER_BEAT = 480

# Color scheme
COLORS = {
    'bg_dark': '#1a1a2e',
    'bg_medium': '#16213e',
    'bg_light': '#0f3460',
    'accent': '#e94560',
    'accent_hover': '#ff6b6b',
    'text': '#eaeaea',
    'text_dim': '#a0a0a0',
    'success': '#4ecca3',
    'warning': '#ffc107',
}

# Genre configurations
GENRES = {
    'EDM': {
        'description': 'Four-on-the-floor, syncopated hats',
        'default_tempo': 128,
    },
    'Rock': {
        'description': 'Driving beat with crashes and fills',
        'default_tempo': 120,
    },
    'Pop': {
        'description': 'Clean, simple groove',
        'default_tempo': 100,
    },
    'Hip-Hop': {
        'description': 'Laid-back, punchy drums',
        'default_tempo': 90,
    },
    'Metal': {
        'description': 'Double kick, heavy and fast',
        'default_tempo': 140,
    },
}


class DrumPatternGenerator:
    """Generates drum patterns for various genres."""

    def __init__(self, genre='EDM', bars=4, complexity=0.5, humanize=True, humanize_intensity=0.5):
        self.genre = genre
        self.bars = bars
        self.complexity = complexity
        self.humanize = humanize
        self.humanize_intensity = humanize_intensity

    def get_velocity(self, base_velocity=100):
        """Apply humanization to velocity."""
        if not self.humanize:
            return base_velocity
        variation = int(30 * self.humanize_intensity)
        return max(40, min(127, base_velocity + random.randint(-variation, variation)))

    def generate_pattern(self):
        """Generate a complete drum pattern."""
        events = []
        total_ticks = self.bars * 4 * TICKS_PER_BEAT

        if self.genre == 'EDM':
            events = self._generate_edm(total_ticks)
        elif self.genre == 'Rock':
            events = self._generate_rock(total_ticks)
        elif self.genre == 'Pop':
            events = self._generate_pop(total_ticks)
        elif self.genre == 'Hip-Hop':
            events = self._generate_hiphop(total_ticks)
        elif self.genre == 'Metal':
            events = self._generate_metal(total_ticks)

        events.sort(key=lambda x: x[0])
        return events

    def _generate_edm(self, total_ticks):
        """EDM: Four-on-the-floor kick, claps on 2&4, syncopated hats."""
        events = []
        bar_ticks = 4 * TICKS_PER_BEAT
        beat_ticks = TICKS_PER_BEAT

        for tick in range(0, total_ticks, beat_ticks):
            # Four-on-the-floor kick
            events.append((tick, DRUM_MAP['kick'], self.get_velocity(110), beat_ticks // 4))

            # Offbeat kicks at higher complexity
            if self.complexity > 0.5 and random.random() < self.complexity * 0.3:
                events.append((tick + beat_ticks // 2, DRUM_MAP['kick'], self.get_velocity(80), beat_ticks // 4))

        # Claps/snares on 2 and 4
        for bar_start in range(0, total_ticks, bar_ticks):
            events.append((bar_start + beat_ticks, DRUM_MAP['clap'], self.get_velocity(105), beat_ticks // 4))
            events.append((bar_start + 3 * beat_ticks, DRUM_MAP['clap'], self.get_velocity(105), beat_ticks // 4))
            # Layer snare for thickness
            events.append((bar_start + beat_ticks, DRUM_MAP['snare'], self.get_velocity(90), beat_ticks // 4))
            events.append((bar_start + 3 * beat_ticks, DRUM_MAP['snare'], self.get_velocity(90), beat_ticks // 4))

        # Hi-hats
        subdivision = beat_ticks // 4 if self.complexity > 0.5 else beat_ticks // 2
        for tick in range(0, total_ticks, subdivision):
            is_offbeat = (tick % beat_ticks) == (beat_ticks // 2)
            use_open = is_offbeat and self.complexity > 0.4 and random.random() < 0.3
            note = DRUM_MAP['open_hh'] if use_open else DRUM_MAP['closed_hh']
            vel = self.get_velocity(90 if tick % beat_ticks == 0 else 70)
            events.append((tick, note, vel, subdivision // 2))

        # Crash on beat 1
        events.append((0, DRUM_MAP['crash'], self.get_velocity(110), beat_ticks // 2))

        return events

    def _generate_rock(self, total_ticks):
        """Rock: Strong backbeat, ride patterns, tom fills."""
        events = []
        bar_ticks = 4 * TICKS_PER_BEAT
        beat_ticks = TICKS_PER_BEAT

        for bar_start in range(0, total_ticks, bar_ticks):
            # Kick pattern - beats 1 and 3, with variations
            events.append((bar_start, DRUM_MAP['kick'], self.get_velocity(110), beat_ticks // 4))
            events.append((bar_start + 2 * beat_ticks, DRUM_MAP['kick'], self.get_velocity(105), beat_ticks // 4))

            # Extra kick hits based on complexity
            if self.complexity > 0.4:
                if random.random() < self.complexity * 0.5:
                    events.append((bar_start + 2 * beat_ticks + beat_ticks // 2, DRUM_MAP['kick'], self.get_velocity(85), beat_ticks // 4))

            # Strong snare on 2 and 4
            events.append((bar_start + beat_ticks, DRUM_MAP['snare'], self.get_velocity(115), beat_ticks // 4))
            events.append((bar_start + 3 * beat_ticks, DRUM_MAP['snare'], self.get_velocity(115), beat_ticks // 4))

            # Ghost notes
            if self.complexity > 0.5:
                ghost_positions = [beat_ticks // 2, beat_ticks + beat_ticks // 2, 2 * beat_ticks + beat_ticks // 2]
                for pos in ghost_positions:
                    if random.random() < self.complexity * 0.4:
                        events.append((bar_start + pos, DRUM_MAP['snare'], self.get_velocity(45), beat_ticks // 8))

        # Hi-hats or ride
        use_ride = self.complexity > 0.6
        subdivision = beat_ticks // 2
        for tick in range(0, total_ticks, subdivision):
            if use_ride:
                vel = self.get_velocity(85 if tick % beat_ticks == 0 else 70)
                events.append((tick, DRUM_MAP['ride'], vel, subdivision // 2))
            else:
                vel = self.get_velocity(90 if tick % beat_ticks == 0 else 75)
                events.append((tick, DRUM_MAP['closed_hh'], vel, subdivision // 2))

        # Crash and open hats
        events.append((0, DRUM_MAP['crash'], self.get_velocity(110), beat_ticks // 2))
        if self.complexity > 0.5 and self.bars >= 4:
            events.append((2 * bar_ticks, DRUM_MAP['crash'], self.get_velocity(100), beat_ticks // 2))

        return events

    def _generate_pop(self, total_ticks):
        """Pop: Clean, simple, pocket-focused groove."""
        events = []
        bar_ticks = 4 * TICKS_PER_BEAT
        beat_ticks = TICKS_PER_BEAT

        for bar_start in range(0, total_ticks, bar_ticks):
            # Simple kick pattern
            events.append((bar_start, DRUM_MAP['kick'], self.get_velocity(105), beat_ticks // 4))
            events.append((bar_start + 2 * beat_ticks, DRUM_MAP['kick'], self.get_velocity(100), beat_ticks // 4))

            # Add kick on "and" of 4 for groove
            if self.complexity > 0.3:
                events.append((bar_start + 3 * beat_ticks + beat_ticks // 2, DRUM_MAP['kick'], self.get_velocity(85), beat_ticks // 4))

            # Snare on 2 and 4
            events.append((bar_start + beat_ticks, DRUM_MAP['snare'], self.get_velocity(110), beat_ticks // 4))
            events.append((bar_start + 3 * beat_ticks, DRUM_MAP['snare'], self.get_velocity(110), beat_ticks // 4))

        # Closed hi-hats on 8ths
        for tick in range(0, total_ticks, beat_ticks // 2):
            is_downbeat = tick % beat_ticks == 0
            vel = self.get_velocity(95 if is_downbeat else 75)
            events.append((tick, DRUM_MAP['closed_hh'], vel, beat_ticks // 4))

        # Subtle open hat accents
        if self.complexity > 0.4:
            for bar_start in range(0, total_ticks, bar_ticks):
                events.append((bar_start + 3 * beat_ticks + beat_ticks // 2, DRUM_MAP['open_hh'], self.get_velocity(80), beat_ticks // 4))

        events.append((0, DRUM_MAP['crash'], self.get_velocity(100), beat_ticks // 2))
        return events

    def _generate_hiphop(self, total_ticks):
        """Hip-Hop: Laid-back, sparse, punchy."""
        events = []
        bar_ticks = 4 * TICKS_PER_BEAT
        beat_ticks = TICKS_PER_BEAT

        for bar_start in range(0, total_ticks, bar_ticks):
            # Boom-bap style kick
            events.append((bar_start, DRUM_MAP['kick'], self.get_velocity(115), beat_ticks // 4))
            events.append((bar_start + 2 * beat_ticks + beat_ticks // 4, DRUM_MAP['kick'], self.get_velocity(100), beat_ticks // 4))

            if self.complexity > 0.5:
                # Extra kick for variation
                events.append((bar_start + 3 * beat_ticks + beat_ticks // 2, DRUM_MAP['kick'], self.get_velocity(90), beat_ticks // 4))

            # Hard snare on 2 and 4
            events.append((bar_start + beat_ticks, DRUM_MAP['snare'], self.get_velocity(120), beat_ticks // 4))
            events.append((bar_start + 3 * beat_ticks, DRUM_MAP['snare'], self.get_velocity(120), beat_ticks // 4))

        # Hi-hats - 8ths with some 16th embellishments
        for tick in range(0, total_ticks, beat_ticks // 2):
            vel = self.get_velocity(85 if tick % beat_ticks == 0 else 65)
            events.append((tick, DRUM_MAP['closed_hh'], vel, beat_ticks // 4))

        # 16th hat rolls at higher complexity
        if self.complexity > 0.6:
            for bar_start in range(0, total_ticks, bar_ticks):
                roll_start = bar_start + 3 * beat_ticks + beat_ticks // 2
                for i in range(3):
                    t = roll_start + i * (beat_ticks // 8)
                    if t < total_ticks:
                        events.append((t, DRUM_MAP['closed_hh'], self.get_velocity(70 - i * 10), beat_ticks // 8))

        # Open hat accents
        for bar_start in range(0, total_ticks, bar_ticks * 2):
            if bar_start + bar_ticks + beat_ticks // 2 < total_ticks:
                events.append((bar_start + bar_ticks + beat_ticks // 2, DRUM_MAP['open_hh'], self.get_velocity(85), beat_ticks // 4))

        return events

    def _generate_metal(self, total_ticks):
        """Metal: Fast double kick, aggressive."""
        events = []
        bar_ticks = 4 * TICKS_PER_BEAT
        beat_ticks = TICKS_PER_BEAT

        # Double kick patterns
        kick_subdivision = beat_ticks // 4 if self.complexity > 0.5 else beat_ticks // 2
        for tick in range(0, total_ticks, kick_subdivision):
            # Skip some hits for groove at lower complexity
            if self.complexity < 0.7 and random.random() > 0.7:
                continue
            vel = self.get_velocity(105 if tick % beat_ticks == 0 else 90)
            events.append((tick, DRUM_MAP['kick'], vel, kick_subdivision // 2))

        # Heavy snare on 2 and 4
        for bar_start in range(0, total_ticks, bar_ticks):
            events.append((bar_start + beat_ticks, DRUM_MAP['snare'], self.get_velocity(127), beat_ticks // 4))
            events.append((bar_start + 3 * beat_ticks, DRUM_MAP['snare'], self.get_velocity(127), beat_ticks // 4))

        # China/ride on 8ths
        for tick in range(0, total_ticks, beat_ticks // 2):
            vel = self.get_velocity(100 if tick % beat_ticks == 0 else 85)
            events.append((tick, DRUM_MAP['ride'], vel, beat_ticks // 4))

        # Crash hits
        events.append((0, DRUM_MAP['crash'], self.get_velocity(120), beat_ticks // 2))
        for bar in range(2, self.bars, 2):
            events.append((bar * bar_ticks, DRUM_MAP['crash'], self.get_velocity(110), beat_ticks // 2))

        return events


def create_midi_file(pattern_events, tempo_bpm):
    """Create a MIDI file from pattern events."""
    mid = MidiFile(ticks_per_beat=TICKS_PER_BEAT)
    track = MidiTrack()
    mid.tracks.append(track)

    tempo = mido.bpm2tempo(tempo_bpm)
    track.append(MetaMessage('set_tempo', tempo=tempo, time=0))
    track.append(MetaMessage('track_name', name='Drums', time=0))

    midi_events = []
    for tick, note, velocity, duration in pattern_events:
        midi_events.append((tick, 'note_on', note, velocity))
        midi_events.append((tick + duration, 'note_off', note, 0))

    midi_events.sort(key=lambda x: (x[0], x[1] == 'note_on'))

    current_tick = 0
    for tick, msg_type, note, velocity in midi_events:
        delta = tick - current_tick
        if msg_type == 'note_on':
            track.append(Message('note_on', note=note, velocity=velocity, time=delta, channel=9))
        else:
            track.append(Message('note_off', note=note, velocity=0, time=delta, channel=9))
        current_tick = tick

    track.append(MetaMessage('end_of_track', time=0))
    return mid


class MidiDrumGeneratorApp:
    """Main application GUI with professional styling."""

    def __init__(self, root):
        self.root = root
        self.root.title("MIDI Drum Generator")
        self.root.geometry("480x620")
        self.root.resizable(False, False)
        self.root.configure(bg=COLORS['bg_dark'])

        # Variables
        self.tempo_var = tk.IntVar(value=128)
        self.bars_var = tk.IntVar(value=4)
        self.complexity_var = tk.DoubleVar(value=0.5)
        self.humanize_var = tk.BooleanVar(value=True)
        self.humanize_intensity_var = tk.DoubleVar(value=0.5)
        self.genre_var = tk.StringVar(value='EDM')

        self._setup_styles()
        self._create_widgets()

    def _setup_styles(self):
        """Configure ttk styles for professional look."""
        style = ttk.Style()
        style.theme_use('clam')

        # Frame styles
        style.configure('Dark.TFrame', background=COLORS['bg_dark'])
        style.configure('Card.TFrame', background=COLORS['bg_medium'])

        # Label styles
        style.configure('Title.TLabel',
                       background=COLORS['bg_dark'],
                       foreground=COLORS['accent'],
                       font=('Segoe UI', 20, 'bold'))
        style.configure('Header.TLabel',
                       background=COLORS['bg_medium'],
                       foreground=COLORS['text'],
                       font=('Segoe UI', 11, 'bold'))
        style.configure('Dark.TLabel',
                       background=COLORS['bg_medium'],
                       foreground=COLORS['text'],
                       font=('Segoe UI', 10))
        style.configure('Dim.TLabel',
                       background=COLORS['bg_medium'],
                       foreground=COLORS['text_dim'],
                       font=('Segoe UI', 9))
        style.configure('Status.TLabel',
                       background=COLORS['bg_dark'],
                       foreground=COLORS['text_dim'],
                       font=('Segoe UI', 10))

        # Button styles
        style.configure('Accent.TButton',
                       background=COLORS['accent'],
                       foreground='white',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(20, 12))
        style.map('Accent.TButton',
                 background=[('active', COLORS['accent_hover'])])

        # Radiobutton styles
        style.configure('Dark.TRadiobutton',
                       background=COLORS['bg_medium'],
                       foreground=COLORS['text'],
                       font=('Segoe UI', 10))

        # Checkbutton styles
        style.configure('Dark.TCheckbutton',
                       background=COLORS['bg_medium'],
                       foreground=COLORS['text'],
                       font=('Segoe UI', 10))

        # Scale styles
        style.configure('Dark.Horizontal.TScale',
                       background=COLORS['bg_medium'],
                       troughcolor=COLORS['bg_light'])

        # Combobox styles
        style.configure('Dark.TCombobox',
                       fieldbackground=COLORS['bg_light'],
                       background=COLORS['bg_light'],
                       foreground=COLORS['text'])

    def _create_widgets(self):
        """Create all GUI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, style='Dark.TFrame', padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="MIDI Drum Generator", style='Title.TLabel')
        title_label.pack(pady=(0, 20))

        # Card frame for controls
        card = ttk.Frame(main_frame, style='Card.TFrame', padding="20")
        card.pack(fill=tk.X, pady=(0, 20))

        # Genre selection
        genre_frame = ttk.Frame(card, style='Card.TFrame')
        genre_frame.pack(fill=tk.X, pady=(0, 15))
        ttk.Label(genre_frame, text="Genre", style='Header.TLabel').pack(anchor=tk.W)

        genre_combo = ttk.Combobox(genre_frame, textvariable=self.genre_var,
                                   values=list(GENRES.keys()), state='readonly',
                                   font=('Segoe UI', 10), width=15)
        genre_combo.pack(anchor=tk.W, pady=(5, 0))
        genre_combo.bind('<<ComboboxSelected>>', self._on_genre_change)

        self.genre_desc = ttk.Label(genre_frame, text=GENRES['EDM']['description'], style='Dim.TLabel')
        self.genre_desc.pack(anchor=tk.W, pady=(3, 0))

        # Tempo control
        tempo_frame = ttk.Frame(card, style='Card.TFrame')
        tempo_frame.pack(fill=tk.X, pady=10)
        ttk.Label(tempo_frame, text="Tempo", style='Header.TLabel').pack(anchor=tk.W)

        tempo_inner = ttk.Frame(tempo_frame, style='Card.TFrame')
        tempo_inner.pack(fill=tk.X, pady=(5, 0))
        tempo_scale = ttk.Scale(tempo_inner, from_=60, to=200, variable=self.tempo_var,
                                orient=tk.HORIZONTAL, style='Dark.Horizontal.TScale',
                                command=self._update_tempo_label)
        tempo_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.tempo_label = ttk.Label(tempo_inner, text="128 BPM", style='Dark.TLabel', width=8)
        self.tempo_label.pack(side=tk.LEFT)

        # Bars selection
        bars_frame = ttk.Frame(card, style='Card.TFrame')
        bars_frame.pack(fill=tk.X, pady=10)
        ttk.Label(bars_frame, text="Length", style='Header.TLabel').pack(anchor=tk.W)

        bars_inner = ttk.Frame(bars_frame, style='Card.TFrame')
        bars_inner.pack(anchor=tk.W, pady=(5, 0))
        for bars in [1, 2, 4, 8]:
            rb = ttk.Radiobutton(bars_inner, text=f"{bars} bar{'s' if bars > 1 else ''}",
                                value=bars, variable=self.bars_var, style='Dark.TRadiobutton')
            rb.pack(side=tk.LEFT, padx=(0, 15))

        # Complexity slider
        complexity_frame = ttk.Frame(card, style='Card.TFrame')
        complexity_frame.pack(fill=tk.X, pady=10)
        ttk.Label(complexity_frame, text="Complexity", style='Header.TLabel').pack(anchor=tk.W)

        complexity_inner = ttk.Frame(complexity_frame, style='Card.TFrame')
        complexity_inner.pack(fill=tk.X, pady=(5, 0))
        complexity_scale = ttk.Scale(complexity_inner, from_=0.0, to=1.0,
                                     variable=self.complexity_var, orient=tk.HORIZONTAL,
                                     style='Dark.Horizontal.TScale',
                                     command=self._update_complexity_label)
        complexity_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.complexity_label = ttk.Label(complexity_inner, text="50%", style='Dark.TLabel', width=8)
        self.complexity_label.pack(side=tk.LEFT)

        # Humanize controls
        humanize_frame = ttk.Frame(card, style='Card.TFrame')
        humanize_frame.pack(fill=tk.X, pady=10)

        humanize_header = ttk.Frame(humanize_frame, style='Card.TFrame')
        humanize_header.pack(fill=tk.X)
        humanize_cb = ttk.Checkbutton(humanize_header, text="Humanize",
                                      variable=self.humanize_var, style='Dark.TCheckbutton',
                                      command=self._toggle_humanize)
        humanize_cb.pack(side=tk.LEFT)
        ttk.Label(humanize_header, text="(velocity variation)", style='Dim.TLabel').pack(side=tk.LEFT, padx=(5, 0))

        humanize_inner = ttk.Frame(humanize_frame, style='Card.TFrame')
        humanize_inner.pack(fill=tk.X, pady=(8, 0))
        ttk.Label(humanize_inner, text="Intensity", style='Dark.TLabel', width=10).pack(side=tk.LEFT)
        self.humanize_scale = ttk.Scale(humanize_inner, from_=0.0, to=1.0,
                                        variable=self.humanize_intensity_var, orient=tk.HORIZONTAL,
                                        style='Dark.Horizontal.TScale',
                                        command=self._update_humanize_label, length=200)
        self.humanize_scale.pack(side=tk.LEFT, padx=(5, 10))
        self.humanize_label = ttk.Label(humanize_inner, text="50%", style='Dark.TLabel', width=5)
        self.humanize_label.pack(side=tk.LEFT)

        # Generate button
        generate_btn = tk.Button(main_frame, text="Generate & Save MIDI",
                                font=('Segoe UI', 12, 'bold'),
                                bg=COLORS['accent'], fg='white',
                                activebackground=COLORS['accent_hover'],
                                activeforeground='white',
                                relief=tk.FLAT, cursor='hand2',
                                padx=30, pady=12,
                                command=self._generate_and_save)
        generate_btn.pack(pady=15)

        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready to generate", style='Status.TLabel')
        self.status_label.pack(pady=5)

    def _on_genre_change(self, event=None):
        genre = self.genre_var.get()
        self.genre_desc.config(text=GENRES[genre]['description'])
        self.tempo_var.set(GENRES[genre]['default_tempo'])
        self._update_tempo_label(None)

    def _update_tempo_label(self, value):
        self.tempo_label.config(text=f"{self.tempo_var.get()} BPM")

    def _update_complexity_label(self, value):
        self.complexity_label.config(text=f"{int(float(value) * 100)}%")

    def _update_humanize_label(self, value):
        self.humanize_label.config(text=f"{int(float(value) * 100)}%")

    def _toggle_humanize(self):
        state = tk.NORMAL if self.humanize_var.get() else tk.DISABLED
        self.humanize_scale.config(state=state)

    def _generate_and_save(self):
        """Generate the drum pattern and save to MIDI file."""
        if mido is None:
            messagebox.showerror("Error",
                "The 'mido' library is not installed.\n\n"
                "Please run: pip install mido")
            return

        generator = DrumPatternGenerator(
            genre=self.genre_var.get(),
            bars=self.bars_var.get(),
            complexity=self.complexity_var.get(),
            humanize=self.humanize_var.get(),
            humanize_intensity=self.humanize_intensity_var.get()
        )

        self.status_label.config(text="Generating pattern...", foreground=COLORS['warning'])
        self.root.update()

        pattern = generator.generate_pattern()
        midi_file = create_midi_file(pattern, self.tempo_var.get())

        genre_short = self.genre_var.get().lower().replace('-', '')
        filename = filedialog.asksaveasfilename(
            defaultextension=".mid",
            filetypes=[("MIDI files", "*.mid"), ("All files", "*.*")],
            initialfile=f"drums_{genre_short}_{self.tempo_var.get()}bpm_{self.bars_var.get()}bars.mid"
        )

        if filename:
            try:
                midi_file.save(filename)
                self.status_label.config(text=f"Saved successfully!", foreground=COLORS['success'])
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file: {e}")
                self.status_label.config(text="Save failed", foreground=COLORS['accent'])
        else:
            self.status_label.config(text="Save cancelled", foreground=COLORS['text_dim'])


def main():
    if mido is None:
        print("Warning: mido library not found. Install with: pip install mido")
        print("The application will run but cannot generate MIDI files.\n")

    root = tk.Tk()
    app = MidiDrumGeneratorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
