import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

from igor2 import binarywave, packed
import numpy as np
import matplotlib
matplotlib.use('TkAgg')
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class maingui:
    def __init__(self, root):
        self.root = root
        self.current_wave_payload = None
        self.current_wave_label = 'Wave'

    def build_notebooks(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both')

        self.tab1 = ttk.Frame(self.notebook)
        self.tab2 = ttk.Frame(self.notebook)

        self.notebook.add(self.tab1, text='Tab 1', sticky='nsew')
        self.notebook.add(self.tab2, text='Tab 2', sticky='nsew')

        self.tab1.grid_columnconfigure(0, weight=1)
        self.tab1.grid_rowconfigure(0, weight=0)
        self.tab1.grid_rowconfigure(1, weight=0)
        self.tab1.grid_rowconfigure(2, weight=1)

        title = ttk.Label(self.tab1, text='PXP File Browser', font=('Segoe UI', 12, 'bold'))
        title.grid(row=0, column=0, padx=12, pady=(10, 0), sticky='w')

        tab2_label = ttk.Label(self.tab2, text='This is Tab 2')
        tab2_label.grid(row=0, column=0, padx=10, pady=10, sticky='w')

        self.buld_tab1_content(self.tab1)

    def buld_tab1_content(self, tab):
        self.frame1 = ttk.Frame(tab)
        self.frame1.grid(row=1, column=0, padx=5, pady=(8, 8), sticky='ew')
        self.frame1.grid_columnconfigure(1, weight=1)

        self.label1 = ttk.Label(self.frame1, text='Select a PXP file:')
        self.label1.grid(row=0, column=0, padx=5, pady=5, sticky='w')

        self.entry1 = ttk.Entry(self.frame1, width=60)
        self.entry1.insert(0, 'E:/Projects/datafrompxp/datafrompxp/t3.pxp')
        self.entry1.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        self.button1 = ttk.Button(self.frame1, text='Browse', command=self.browse_file)
        self.button1.grid(row=0, column=2, padx=5, pady=5)

        self.button2 = ttk.Button(self.frame1, text='Load', command=self.load_pxp_file)
        self.button2.grid(row=0, column=3, padx=5, pady=5)

        self.label2 = ttk.Label(self.frame1, text='Loading method:')
        self.label2.grid(row=1, column=0, padx=5, pady=5, sticky='w')

        self.loadingmethod = tk.StringVar()
        self.combobox1 = ttk.Combobox(
            self.frame1,
            textvariable=self.loadingmethod,
            values=list(loadingmethods.keys()),
            state='readonly',
        )
        self.combobox1.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        self.combobox1.set('Igor 8')

        self.contentpane = ttk.Panedwindow(tab, orient='horizontal')
        self.contentpane.grid(row=2, column=0, padx=5, pady=(0, 8), sticky='nsew')

        self.pxptreeframe = ttk.Frame(self.contentpane)
        self.waveframe = ttk.Frame(self.contentpane)
        self.contentpane.add(self.pxptreeframe, weight=1)
        self.contentpane.add(self.waveframe, weight=3)

        self.pxptreeframe.grid_rowconfigure(0, weight=1)
        self.pxptreeframe.grid_columnconfigure(0, weight=1)
        self.treeviewer = PXPtreeviewer(self.pxptreeframe, None, on_select=self.display_wave_data)
        self.treeviewer.build_empty_tree()

        # --- Wave overview / Wave plot: draggable vertical pane ---
        self.waveframe.grid_rowconfigure(0, weight=1)
        self.waveframe.grid_columnconfigure(0, weight=1)

        self.wave_vpane = ttk.Panedwindow(self.waveframe, orient='vertical')
        self.wave_vpane.grid(row=0, column=0, padx=6, pady=6, sticky='nsew')

        # -- Wave overview pane --
        self.wave_overview_frame = ttk.LabelFrame(self.wave_vpane, text='Wave overview', padding=(8, 6))
        self.wave_overview_frame.grid_columnconfigure(0, weight=1)
        self.wave_overview_frame.grid_rowconfigure(1, weight=1)

        self.wave_overview_header = ttk.Frame(self.wave_overview_frame)
        self.wave_overview_header.grid(row=0, column=0, sticky='ew')
        self.wave_overview_header.grid_columnconfigure(0, weight=1)

        self.wave_title = ttk.Label(self.wave_overview_header, text='Wave preview', font=('Segoe UI', 10, 'bold'))
        self.wave_title.grid(row=0, column=0, padx=(0, 8), pady=(0, 4), sticky='w')

        self.export_button = ttk.Button(self.wave_overview_header, text='Export wave Data', command=self.export_wave_data)
        self.export_button.grid(row=0, column=1, padx=(8, 0), pady=(0, 4), sticky='e')

        # scrollbar for when the wave summary text is too long to fit
        self.wave_summary_scrollbar = ttk.Scrollbar(self.wave_overview_frame, orient='vertical')
        self.wave_summary_scrollbar.grid(row=1, column=1, sticky='ns', padx=(0, 4), pady=(0, 4))

        self.wave_summary_label = ttk.Label(
            self.wave_overview_frame,
            text='Wave data will be displayed here',
            justify='left',
            anchor='nw',
            wraplength=680,
        )
        self.wave_summary_label.grid(row=1, column=0, sticky='nsew')
        # keep wraplength in sync with the actual pane width so text reflows nicely
        self.wave_summary_label.bind('<Configure>', self._on_wave_summary_configure)

        # -- Wave plot pane --
        self.wave_plot_frame = ttk.LabelFrame(self.wave_vpane, text='Wave plot', padding=(8, 6))
        self.wave_plot_frame.grid_rowconfigure(0, weight=1)
        self.wave_plot_frame.grid_columnconfigure(0, weight=1)

        # initial split: overview gets less space, plot gets more; user can drag freely afterwards
        self.wave_vpane.add(self.wave_overview_frame, weight=1)
        self.wave_vpane.add(self.wave_plot_frame, weight=3)

    def _on_wave_summary_configure(self, event):
        # keep the label wrapping to the current width of its pane instead of a fixed 680px
        new_wraplength = max(event.width - 10, 50)
        self.wave_summary_label.configure(wraplength=new_wraplength)

    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[('PXP files', '*.pxp')])
        if filename:
            self.entry1.delete(0, tk.END)
            self.entry1.insert(0, filename)

    def load_pxp_file(self):
        # before loading a new file, clear the current wave display and tree
        self.clear_wave_display()
        self.treeviewer.flush_tree()

        wavename = self.entry1.get().strip()
        if not wavename:
            return
        if self.combobox1.get() not in loadingmethods:
            return

        self.loadingclass = loadingmethods[self.combobox1.get()]
        self.loader = self.loadingclass(self.root)
        data = self.loader.load_pxp_file(wavename)

        self.treeviewer.flush_tree()
        self.treeviewer.build_empty_tree()
        self.treeviewer.populate_tree(self.treeviewer.tree, '', data[1]['root'])
        self.show_wave_placeholder('Select a wave to display it here')
        self.flush_wave_plot()

    def clear_wave_display(self):
        self.current_wave_payload = None
        self.current_wave_label = 'Wave'
        if hasattr(self, 'wave_title'):
            self.wave_title.configure(text='Wave preview')
        if hasattr(self, 'wave_summary_label'):
            self.wave_summary_label.configure(text='Wave data will be displayed here')
        if hasattr(self, 'export_button'):
            self.export_button.configure(state='disabled')
    
    def flush_wave_plot(self):
        # update the plot with a whit pixel [[0, 0], [0, 0]] to clear the previous plot
        if hasattr(self, 'wave_processor'):
            self.wave_processor.display_wave([[0, 0], [0, 0]])

    def _normalize_wave_payload(self, value):
        if hasattr(value, 'tolist'):
            return value.tolist()
        return value

    def _is_array_like_payload(self, value):
        return hasattr(value, 'shape') or isinstance(value, (list, tuple))

    def _extract_wave_payload(self, node):
        if node is None:
            return None
        if hasattr(node, 'wave'):
            payload = self._extract_wave_payload(getattr(node, 'wave'))
            if payload is not None and self._is_array_like_payload(payload):
                return payload
        if isinstance(node, dict):
            for key in ('wData', b'wData', 'data', b'data'):
                if key in node:
                    payload = self._normalize_wave_payload(node[key])
                    if self._is_array_like_payload(payload) or isinstance(payload, (bytes, bytearray, str)):
                        return payload
            wave_node = node.get('wave', node.get(b'wave'))
            if wave_node is not None:
                payload = self._extract_wave_payload(wave_node)
                if payload is not wave_node and self._is_array_like_payload(payload):
                    return payload
            for value in node.values():
                payload = self._extract_wave_payload(value)
                if payload is not value and payload is not None and self._is_array_like_payload(payload):
                    return payload
            return node
        if hasattr(node, 'wData'):
            return self._normalize_wave_payload(getattr(node, 'wData'))
        if hasattr(node, 'data') and not isinstance(node, (bytes, bytearray, str, list, tuple)):
            data_value = getattr(node, 'data')
            if isinstance(data_value, dict):
                payload = self._extract_wave_payload(data_value)
                if payload is not None and self._is_array_like_payload(payload):
                    return payload
            else:
                return self._normalize_wave_payload(data_value)
        return self._normalize_wave_payload(node)

    def _payload_to_lines(self, value):
        value = self._normalize_wave_payload(value)
        if isinstance(value, (bytes, bytearray)):
            return [value.decode(errors='replace')]
        if isinstance(value, str):
            return [value]
        if isinstance(value, (list, tuple)):
            if value and all(not isinstance(item, (list, tuple)) for item in value):
                return [str(item) for item in value]
            lines = []
            for item in value:
                if isinstance(item, (list, tuple)):
                    lines.append('\t'.join(str(cell) for cell in item))
                else:
                    lines.append(str(item))
            return lines
        return [str(value)]

    def _brief_wave_summary(self, value, path='Wave'):
        payload = self._normalize_wave_payload(value)
        shape = getattr(payload, 'shape', None)
        dtype = getattr(payload, 'dtype', None)
        preview = ''

        if shape is not None:
            try:
                if len(shape) == 0:
                    preview = f'value: {payload.item()}' if hasattr(payload, 'item') else f'value: {payload}'
                elif len(shape) == 1:
                    preview_values = self._payload_to_lines(payload)[:6]
                    preview = 'preview: ' + ', '.join(preview_values)
                else:
                    preview = 'preview: first rows hidden to keep the UI responsive'
            except Exception:
                preview = 'preview unavailable'
            summary = [f'{path}', f'shape: {tuple(shape)}']
            if dtype is not None:
                summary.append(f'dtype: {dtype}')
            if preview:
                summary.append(preview)
            return '\n'.join(summary)

        if isinstance(payload, (list, tuple)):
            summary = [f'{path}', f'items: {len(payload)}']
            preview_items = [str(item) for item in payload[:6]]
            if preview_items:
                # performance: only show first 200 items in the preview to avoid freezing the UI for large lists
                summary.append('preview: ' + ', '.join(preview_items[:200]))
            return '\n'.join(summary)

        if isinstance(payload, (bytes, bytearray)):
            return f'{path}\ntext: {payload.decode(errors="replace")[:200]}'

        return f'{path}\nvalue: {payload}'

    def _set_wave_summary(self, text):
        if not hasattr(self, 'wave_summary_label'):
            return
        self.wave_summary_label.configure(text=text)
        self.wave_overview_frame.update_idletasks()

        # size the scrollbar thumb relative to how tall the text actually is
        # vs. the space currently given to it by the pane (no more forced height)
        label_height = self.wave_summary_label.winfo_reqheight()
        visible_height = max(self.wave_summary_label.winfo_height(), 1)

        if label_height > visible_height:
            fraction_visible = visible_height / label_height
            self.wave_summary_scrollbar.set(0, fraction_visible)
        else:
            self.wave_summary_scrollbar.set(0, 1)

    def export_wave_data(self):
        if self.current_wave_payload is None:
            return
        filename = filedialog.asksaveasfilename(
            defaultextension='.txt',
            filetypes=[('Text files', '*.txt')],
            title='Export wave data',
        )
        if not filename:
            return
        lines = self._payload_to_lines(self.current_wave_payload)
        with open(filename, 'w', encoding='utf-8', newline='\n') as handle:
            handle.write('\n'.join(lines))

    def _update_wave_scrollregion(self, event=None):
        return

    def show_wave_placeholder(self, text):
        self.current_wave_payload = None
        self.current_wave_label = text
        self._set_wave_summary(text)
        if hasattr(self, 'export_button'):
            self.export_button.configure(state='disabled')

    def display_wave_data(self, node, path=''):
        value = self._extract_wave_payload(node)
        if value is None:
            self.show_wave_placeholder('Select a wave or value leaf to display it here')
            return

        self.current_wave_payload = value
        self.current_wave_label = path or 'Wave'
        self.wave_title.configure(text=self.current_wave_label)
        if hasattr(self, 'export_button'):
            self.export_button.configure(state='normal')

        if isinstance(node, dict) and value is node:
            self._set_wave_summary('No wave data found on this node')
            return

        value = self._coerce_display_value(value)
        summary = self._brief_wave_summary(value, self.current_wave_label)
        self._set_wave_summary(summary)
        self.preview_wave(value)

    def preview_wave(self, value, summary=None):
        try:
            # keep a single WaveProcessor instance alive on the frame instead of
            # creating a new one (and a new stacked canvas) on every selection
            if not hasattr(self, 'wave_processor') or self.wave_processor.root is not self.wave_plot_frame:
                self.wave_processor = WaveProcessor(self.wave_plot_frame)
            self.wave_processor.display_wave(value)
        except Exception as e:
            print('preview_wave called with value:', value, '-> error:', e)

    def _coerce_display_value(self, value):
        if isinstance(value, dict):
            for key in ('wData', b'wData', 'data', b'data'):
                if key in value:
                    return self._coerce_display_value(value[key])
            return value
        else:
            return value


class WaveProcessor:
    """
    Renders 0D/1D/2D/3D wave data into `root` (a tk container, e.g. wave_plot_frame).
    Reuses a single Figure/canvas and redraws it (instead of stacking new canvases),
    and resizes the figure smoothly whenever the container is resized (e.g. by
    dragging the overview/plot pane sash).
    """

    def __init__(self, root):
        self.root = root
        self.fig = None
        self.ax = None
        self.canvas = None
        self._resize_job = None
        self._last_size = None  # (width_px, height_px) already rendered at

        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

    def _clear_root(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.fig = None
        self.ax = None
        self.canvas = None
        self._last_size = None
        if self._resize_job is not None:
            self.root.after_cancel(self._resize_job)
            self._resize_job = None

    def _current_container_size(self):
        # the container (wave_plot_frame) is already realized/visible by the
        # time a wave is selected, so we can size the figure correctly up
        # front instead of drawing at matplotlib's default size and then
        # snapping to the real size a moment later
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        # fall back to a sane default if the container hasn't been mapped yet
        if width <= 1 or height <= 1:
            width, height = 640, 480
        return width, height

    def _ensure_canvas(self):
        if self.canvas is not None:
            return
        width, height = self._current_container_size()
        dpi = 100
        w_in = max(width / dpi, 0.1)
        h_in = max(height / dpi, 0.1)

        self.fig = Figure(figsize=(w_in, h_in), dpi=dpi)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        widget = self.canvas.get_tk_widget()
        widget.grid(row=0, column=0, sticky='nsew')
        widget.bind('<Configure>', self._on_resize)
        self._last_size = (width, height)

    def _on_resize(self, event):
        # debounce: rapid <Configure> events fire continuously while the
        # sash is being dragged, so only redraw ~60ms after it settles
        if self._resize_job is not None:
            self.root.after_cancel(self._resize_job)
        self._resize_job = self.root.after(60, lambda: self._apply_resize(event.width, event.height))

    def _apply_resize(self, width, height):
        self._resize_job = None
        if self.fig is None or width <= 1 or height <= 1:
            return
        # the initial <Configure> fired right after gridding the canvas often
        # reports the same size we already sized the figure for (or a
        # sub-pixel-rounding difference) -- skip the redundant redraw so the
        # plot doesn't visibly "snap" a second time right after appearing
        if self._last_size == (width, height):
            return
        self._last_size = (width, height)

        w_in = max(width / self.fig.dpi, 0.1)
        h_in = max(height / self.fig.dpi, 0.1)
        self.fig.set_size_inches(w_in, h_in, forward=True)
        self.fig.tight_layout()
        self.canvas.draw_idle()

    def process_wave(self, wave):
        if isinstance(wave, binarywave.BinaryWave):
            if wave.rank == 0:
                print('0D wave:', wave)
            elif wave.rank == 1:
                print('1D wave:', wave)
            elif wave.rank == 2:
                print('2D wave:', wave)
            elif wave.rank == 3:
                print('3D wave:', wave)
            else:
                print('Wave with rank > 3:', wave)
        else:
            print('Not a binarywave:', wave)

    def display_wave(self, wave):
        if isinstance(wave, (list, tuple)):
            if len(wave) == 0:
                print('Empty wave:', wave)
                return
            array = np.array(wave)
            if array.ndim == 0:
                self.imshow_0d_array(array)
            elif array.ndim == 1:
                self.imshow_1d_array(array)
            elif array.ndim == 2:
                self.imshow_2d_array(array)
            elif array.ndim == 3:
                self.imshow_3d_array(array)
            else:
                print('Wave with rank > 3:', wave)
        elif isinstance(wave, binarywave.BinaryWave):
            print('BinaryWave detected:', wave)
        else:
            print('Not a binarywave:', wave)

    def imshow_0d_array(self, array):
        self._clear_root()
        value = array.item() if hasattr(array, 'item') else array
        label = ttk.Label(self.root, text='0D array value: {}'.format(value))
        label.grid(row=0, column=0, padx=5, pady=5, sticky='nw')

    def imshow_1d_array(self, array):
        self._clear_root()
        self._ensure_canvas()
        self.ax.plot(array, linewidth=0.8)
        self.ax.set_title('1D Array')
        self.ax.set_xlabel('Index')
        self.ax.set_ylabel('Value')
        self.fig.tight_layout()
        self.canvas.draw()

    def imshow_2d_array(self, array):
        self._clear_root()
        self._ensure_canvas()
        self.ax.imshow(array, aspect='auto')
        self.ax.set_title('2D Array')
        self.fig.tight_layout()
        self.canvas.draw()

    def imshow_3d_array(self, array, slice_index=0):
        self._clear_root()
        self._ensure_canvas()
        self.ax.imshow(array[slice_index], aspect='auto')
        self.ax.set_title('3D Array - Slice {}'.format(slice_index))
        self.fig.tight_layout()
        self.canvas.draw()


class igor8loader:
    def __init__(self, root):
        self.root = root

    def load_pxp_file(self, wavename):
        print('Loading pxp file:', wavename)
        return packed.load(wavename)


class igor9loader:
    def __init__(self, root):
        self.root = root

    def load_pxp_file(self, wavename):
        print('Loading pxp file:', wavename)
        return packed.load(wavename)


class PXPtreeviewer:
    def __init__(self, root, data, on_select=None):
        self.root = root
        self.data = data
        self.on_select = on_select
        self.tree = None
        self.node_map = {}

    def flush_tree(self):
        if self.tree is not None:
            self.tree.destroy()
            self.tree = None
        self.node_map = {}

    def build_empty_tree(self):
        self.tree = ttk.Treeview(self.root, height=24, show='tree')
        self.tree.grid(row=0, column=0, padx=(12, 8), pady=12, sticky='nsew')
        self.tree.bind('<<TreeviewSelect>>', self.handle_selection)

        self.root_node = self.tree.insert('', 'end', text='PXP File', open=True)
        self.node_map[self.root_node] = self.data

        self.vsb = ttk.Scrollbar(self.root, orient='vertical', command=self.tree.yview)
        self.vsb.grid(row=0, column=1, padx=(0, 8), pady=12, sticky='ns')
        self.tree.configure(yscrollcommand=self.vsb.set)

    def populate_tree(self, tree, parent, node, path=''):
        if isinstance(node, dict):
            for key, value in node.items():
                name = key.decode() if isinstance(key, bytes) else str(key)
                try:
                    item_path = f'{path}/{name}' if path else name
                    item_id = tree.insert(parent, 'end', text=name, values=(item_path,))
                    self.node_map[item_id] = value
                    if isinstance(value, dict):
                        self.populate_tree(tree, item_id, value, item_path)
                except Exception:
                    print('Error inserting node:', name, 'at path:', path)
        else:
            try:
                leaf_label = path.rsplit('/', 1)[-1] if path else 'wave'
                item_id = tree.insert(parent, 'end', text=leaf_label, values=(path,))
                self.node_map[item_id] = node
            except Exception:
                print('Error inserting wave node at path:', path)

    def handle_selection(self, event):
        tree = self.tree
        if tree is None:
            return
        selection = tree.selection()
        if not selection or self.on_select is None:
            return
        item_id = selection[0]
        node = self.node_map.get(item_id)
        path_values = tree.item(item_id, 'values')
        path = path_values[0] if path_values else tree.item(item_id, 'text')
        self.on_select(node, path)

    def insert_nodes(self, parent, data):
        if self.tree is None:
            return
        if isinstance(data, dict):
            for key, value in data.items():
                node = self.tree.insert(parent, 'end', text=key, open=False)
                self.insert_nodes(node, value)
        elif isinstance(data, list):
            for index, item in enumerate(data):
                node = self.tree.insert(parent, 'end', text=f'Item {index}', open=False)
                self.insert_nodes(node, item)


class TreeBrowser(ttk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.label = ttk.Label(self, text='Tree Browser')
        self.tree = ttk.Treeview(self, show='tree')
        vsb = ttk.Scrollbar(self, orient='vertical', command=self.tree.yview)
        hsb = ttk.Scrollbar(self, orient='horizontal', command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')

        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.add_node('', 'Root Node', open_=True)

    def add_node(self, parent, text, node_id=None, open_=False):
        kwargs = {'text': text, 'open': open_}
        if node_id is not None:
            return self.tree.insert(parent, 'end', node_id, **kwargs)
        return self.tree.insert(parent, 'end', **kwargs)

    def clear(self):
        self.tree.delete(*self.tree.get_children())

    def remove_node(self, node_id):
        if self.tree.exists(node_id):
            self.tree.delete(node_id)

    def get_selected_path(self):
        sel = self.tree.selection()
        if not sel:
            return []
        item = sel[0]
        path = [self.tree.item(item, 'text')]
        parent = self.tree.parent(item)
        while parent:
            path.insert(0, self.tree.item(parent, 'text'))
            parent = self.tree.parent(parent)
        return path


loadingmethods = {'Igor 8': igor8loader, 'Igor 9': igor9loader}


if __name__ == '__main__':
    root = tk.Tk()
    root.title('PXP File Browser')
    root.geometry('1200x750')
    app = maingui(root)
    app.build_notebooks()
    root.mainloop()
