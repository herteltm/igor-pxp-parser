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

        self.waveframe.grid_rowconfigure(0, weight=0)
        self.waveframe.grid_rowconfigure(1, weight=0)
        self.waveframe.grid_rowconfigure(2, weight=1)
        self.waveframe.grid_columnconfigure(0, weight=1)

        self.wave_overview_frame = ttk.LabelFrame(self.waveframe, text='Wave overview', padding=(8, 6), height=150)
        self.wave_overview_frame.grid(row=0, column=0, padx=6, pady=(6, 4), sticky='ew')
        self.wave_overview_frame.grid_columnconfigure(0, weight=1)

        self.wave_overview_header = ttk.Frame(self.wave_overview_frame)
        self.wave_overview_header.grid(row=0, column=0, sticky='ew')
        self.wave_overview_header.grid_columnconfigure(0, weight=1)

        self.wave_title = ttk.Label(self.wave_overview_header, text='Wave preview', font=('Segoe UI', 10, 'bold'))
        self.wave_title.grid(row=0, column=0, padx=(0, 8), pady=(0, 4), sticky='w')

        self.export_button = ttk.Button(self.wave_overview_header, text='Export wave Data', command=self.export_wave_data)
        self.export_button.grid(row=0, column=1, padx=(8, 0), pady=(0, 4), sticky='e')

        # give add a scrollbar if the wave summary text is too long to fit in the label
        self.wave_summary_scrollbar = ttk.Scrollbar(self.wave_overview_frame, orient='vertical')
        self.wave_summary_scrollbar.grid(row=1, column=1, sticky='ns', padx=(0, 4), pady=(0, 4))

        self.wave_summary_label = ttk.Label(
            self.wave_overview_frame,
            text='Wave data will be displayed here',
            justify='left',
            anchor='w',
            wraplength=680,
        )
        self.wave_summary_label.grid(row=1, column=0, sticky='ew')

        self.wave_splitter = ttk.Separator(self.waveframe, orient='horizontal')
        self.wave_splitter.grid(row=1, column=0, padx=6, pady=(2, 4), sticky='ew')

        self.wave_plot_frame = ttk.LabelFrame(self.waveframe, text='Wave plot', padding=(8, 6))
        self.wave_plot_frame.grid(row=2, column=0, padx=6, pady=(0, 6), sticky='nsew')
        self.wave_plot_frame.grid_rowconfigure(0, weight=1)
        self.wave_plot_frame.grid_columnconfigure(0, weight=1)

        #self.wave_plot_placeholder = ttk.Label(
        #    self.wave_plot_frame,
        #    text='Matplotlib plot area will be added in a future commit',
        #    justify='center',
        #    anchor='center',
        #)
        #self.wave_plot_placeholder.grid(row=0, column=0, sticky='nsew')

        #self.show_wave_placeholder('Select a wave to view its summary')

    def browse_file(self):
        filename = filedialog.askopenfilename(filetypes=[('PXP files', '*.pxp')])
        if filename:
            self.entry1.delete(0, tk.END)
            self.entry1.insert(0, filename)

    def load_pxp_file(self):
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

    def clear_wave_display(self):
        self.current_wave_payload = None
        self.current_wave_label = 'Wave'
        if hasattr(self, 'wave_title'):
            self.wave_title.configure(text='Wave preview')
        if hasattr(self, 'wave_summary_label'):
            self.wave_summary_label.configure(text='Wave data will be displayed here')
        if hasattr(self, 'export_button'):
            self.export_button.configure(state='disabled')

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
                # performance update: only display the first 200 Items in the preview to avoid freezing the UI for large lists
                summary.append('preview: ' + ', '.join(preview_items[:200])) 
            return '\n'.join(summary)

        if isinstance(payload, (bytes, bytearray)):
            return f'{path}\ntext: {payload.decode(errors="replace")[:200]}'

        return f'{path}\nvalue: {payload}'
        ''' old version:
        def _set_wave_summary(self, text):
            if hasattr(self, 'wave_summary_label'): 

                self.wave_summary_label.configure(text=text,
                    #wraplength=320# permit the label to wrap text at 320 pixels in 
                )
                self.wave_overview_frame.grid_propagate(False)
                self.wave_overview_frame.configure(height=150)
                # update the scrollbar, so that it reflects the new content size
                self.wave_summary_scrollbar.update_idletasks()
        '''
    def _set_wave_summary(self, text):
        if hasattr(self, 'wave_summary_label'):
            self.wave_summary_label.configure(text=text)

            self.wave_overview_frame.configure(height=150)
            self.wave_overview_frame.grid_propagate(False)

            self.wave_overview_frame.update_idletasks()

            # Actual requested height of the label
            label_height = self.wave_summary_label.winfo_reqheight()

            # Visible height
            visible_height = 250

            if label_height > visible_height:
                fraction_visible = visible_height / label_height
                self.wave_summary_scrollbar.set(0, fraction_visible)
            else:
                self.wave_summary_scrollbar.set(0, 1)

    def _set_plot_placeholder(self, text):
        if hasattr(self, 'wave_plot_placeholder'):
            self.wave_plot_placeholder.configure(text=text)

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
        self._set_plot_placeholder('Matplotlib plot area will be added in a future commit')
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
            self._set_plot_placeholder('Matplotlib plot area will be added in a future commit')
            return

        value = self._coerce_display_value(value)
        summary = self._brief_wave_summary(value, self.current_wave_label)
        self._set_wave_summary(summary)
        #self._set_plot_placeholder('Matplotlib plot area will be added in a future commit')
        # remove the show_save_placehold
        self.preview_wave(value)
        #print(value)
    
    def preview_wave(self, value, summary=None):
        #if isinstance(value, binarywave.BinaryWave):
        try:
            processor = WaveProcessor(self.wave_plot_frame)
            processor.display_wave(value)
            #if summary is not None:
            #    summary2floatarray = np.array([float(x) for x in summary.split()])
            #    processor = WaveProcessor(summary2floatarray)#self.wave_plot_frame)
            #    processor.display_wave(summary2floatarray)
        except Exception as e:
            self._set_plot_placeholder(f'Matplotlib plot area will be added in a future commit\nError displaying wave: {e}')
        pass
        # we will add the preview plot logic later here
    

    
    # this function is used to coerce the value into a displayable format, especially for complex data structures and to plot 'wData' or 'data' attributes of the wave. It handles various data types and ensures that the value is suitable for display in the GUI.
    def _coerce_display_value(self, value):
        if isinstance(value, dict):
            for key in ('wData', b'wData', 'data', b'data'):
                if key in value:
                    return self._coerce_display_value(value[key])
            return value
        else:
            return value

class WaveProcessor:
    def __init__(self, root):
        self.root = root
        self.build_wave_plot()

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
        if isinstance(wave, list) or isinstance(wave, tuple):
            if len(wave) == 0:
                print('Empty wave:', wave)
            # check if the wave is 1D
            wave = np.array(wave)
            if wave.ndim == 1:
                self.imshow_1d_array(wave)
            # check if the wave is 2D
            elif wave.ndim == 2:
                self.imshow_2d_array(wave)
            elif wave.ndim == 3:
                self.imshow_3d_array(wave)
            else:
                print('Wave with rank > 3:', wave)
        elif isinstance(wave, binarywave.BinaryWave):
            if wave.rank == 0:
                self.display_0d_wave(wave)
            elif wave.rank == 1:
                self.display_1d_wave(wave)
            elif wave.rank == 2:
                self.display_2d_wave(wave)
            elif wave.rank == 3:
                self.display_3d_wave(wave)
            else:
                print('Wave with rank > 3:', wave)
        else:
            print('Not a binarywave:', wave)

    def imshow_0d_array(self, array):
        # Display a 0D array as a single value in a label
        value = array.item() if hasattr(array, 'item') else array
        self.label = ttk.Label(self.root, text='0D array value: {}'.format(value))
        self.label.grid(row=3, column=0, padx=5, pady=5)

    # adjusted the imshow_1d_array to use the wave_plot_frame (root) as the master for the canvas, and added a resize event handler to adjust the figure size when the frame is resized.
    def imshow_1d_array(self, array):
        # Display a 1D array as a line plot
        self.fig = Figure(figsize=(4, 3), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.plot(array)
        self.ax.set_title("1D Array")

        canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.grid(row=0, column=0, sticky='nsew')

        def on_resize(event):
            w, h = event.width / self.fig.dpi, event.height / self.fig.dpi
            self.fig.set_size_inches(w, h)
            canvas.draw()

        widget.bind('<Configure>', on_resize)

    # adjusted the imshow_2d_array to use the wave_plot_frame (root) as the master for the canvas, and added a resize event handler to adjust the figure size when the frame is resized.
    def imshow_2d_array(self, array):
        self.fig = Figure(figsize=(4, 3), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.imshow(array, aspect='auto')
        self.ax.set_title("2D Array")

        canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        canvas.draw()

        widget = canvas.get_tk_widget()
        widget.grid(row=0, column=0, sticky='nsew')

        def on_resize(event):
            w, h = max(event.width / self.fig.dpi, 1), max(event.height / self.fig.dpi, 1)
            self.fig.set_size_inches(w, h)
            canvas.draw()

        widget.bind('<Configure>', on_resize)

    # adjusted the imshow_3d_array to use the wave_plot_frame (root) as the master for the canvas, and added a resize event handler to adjust the figure size when the frame is resized. It also allows displaying a specific slice of the 3D array.
    def imshow_3d_array(self, array, slice_index=0):
        self.fig = Figure(figsize=(4, 3), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.imshow(array[slice_index], aspect='auto')
        self.ax.set_title("3D Array - Slice {}".format(slice_index))

        canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        canvas.draw()
        widget = canvas.get_tk_widget()
        widget.grid(row=0, column=0, sticky='nsew')

        def on_resize(event):
            w, h = event.width / self.fig.dpi, event.height / self.fig.dpi
            self.fig.set_size_inches(w, h)
            canvas.draw()

        widget.bind('<Configure>', on_resize)

    def build_wave_plot(self):
        # Call this ONCE, e.g. in __init__, not every time you have new data
        self.fig = Figure(dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.widget = self.canvas.get_tk_widget()
        self.widget.grid(row=0, column=0, sticky='nsew')

        self.widget.bind('<Configure>', self._on_wave_resize)

    def _on_wave_resize(self, event):
        if event.width < 10 or event.height < 10:
            return
        w, h = event.width / self.fig.dpi, event.height / self.fig.dpi
        self.fig.set_size_inches(w, h, forward=True)  # forward=True resizes the Tk widget too
        self.canvas.draw_idle()

    def display_0d_wave(self, wave):
        value = wave.data[0]
        self.label = ttk.Label(self.root, text='0D wave value: {}'.format(value))
        self.label.grid(row=3, column=0, padx=5, pady=5)

    def display_1d_wave(self, wave, root):
        # clean up any previous widgets in the waveframe
        for widget in self.waveframe.winfo_children():
            widget.destroy()
        # clear previous self.fig and self.ax if they exist
        if hasattr(self, 'fig'):
            del self.fig
        if hasattr(self, 'ax'):
            del self.ax
        self.fig = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.ax.plot(wave.data)
        self.ax.set_title("1D Wave")

        self.ax.set_xlabel("Index")
        self.ax.set_ylabel("Value")

        canvas = FigureCanvasTkAgg(self.fig, master=root)
        canvas.draw()

        canvas.get_tk_widget().grid(row=3, column=0, padx=5, pady=5)


    def display_2d_wave_plot(self, wave, root):
        # Call this whenever you have new data — reuses the same figure/canvas
        self.ax.clear()
        self.ax.imshow(wave, aspect='auto')
        self.ax.set_title("2D Array")
        self.canvas.draw_idle()

    def display_3d_wave(self, wave, root, slice_index=0):
        # clean up any previous widgets in the waveframe
        for widget in self.waveframe.winfo_children():
            widget.destroy()
        # clear previous self.fig and self.ax if they exist
        if hasattr(self, 'fig'):
            del self.fig
        if hasattr(self, 'ax'):
            del self.ax
        self.fig = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)

        # Display the slice_index of the 3D wave
        self.ax.imshow(wave.data[slice_index], aspect='auto')
        self.ax.set_title("3D Wave - Slice 0")
        
        canvas = FigureCanvasTkAgg(self.fig, master=root)
        canvas.draw()

        canvas.get_tk_widget().grid(row=3, column=0, padx=5, pady=5)

    def update_3d_wave_display(self, wave, root, slice_index):
        # Update the display for a specific slice of the 3D wave
        if hasattr(self, 'ax'):
            self.ax.clear()
            self.ax.imshow(wave.data[slice_index], aspect='auto')
            self.ax.set_title(f"3D Wave - Slice {slice_index}")
            self.fig.canvas.draw()

    def display_wdata(self, wdata, frame):
        # wdata is an N-dimensional array or list of lists
        if isinstance(wdata, (list, tuple)):
            ndim = self._sequence_shape(wdata)
            if len(ndim) == 0:
                self.display_0d_wave(wdata)
            elif len(ndim) == 1:
                self.display_1d_wave(wdata)
            elif len(ndim) == 2:
                self.display_2d_wave(wdata)
            elif len(ndim) == 3:
                self.display_3d_wave(wdata)
            else:
                print('Wave with rank > 3:', wdata)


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
