# create tkinter GUI root element

# tk problem quickfix:
import os, sys, glob

#fix for the error: "TclError: Can't find a usable tk.tcl in the following directories: ..."
#set TCL_LIBRARY=C:\Users\volib\AppData\Local\Programs\Python\Python313\tcl\tcl8.6
#set TK_LIBRARY=C:\Users\volib\AppData\Local\Programs\Python\Python313\tcl\tk8.6
# hotfix that only works for my system but it must also work on other systems
#os.environ['TCL_LIBRARY'] = r'C:\Users\volib\AppData\Local\Programs\Python\Python313\tcl\tcl8.6'
#os.environ['TK_LIBRARY'] = r'C:\Users\volib\AppData\Local\Programs\Python\Python313\tcl\tk8.6'

def fix_tcl_tk_windows():
    if sys.platform != "win32":
        return  # macOS/Linux normally don't need this

    if "TCL_LIBRARY" in os.environ and "TK_LIBRARY" in os.environ:
        return  # already set, don't override

    # sys.base_prefix works correctly inside venvs (points to the real Python install)
    base = sys.base_prefix
    tcl_root = os.path.join(base, "tcl")

    if not os.path.isdir(tcl_root):
        return  # nothing to fix, let it fail naturally with the original error

    def find_lib(prefix):
        matches = sorted(glob.glob(os.path.join(tcl_root, f"{prefix}*")))
        return matches[-1] if matches else None

    tcl_lib = find_lib("tcl8")
    tk_lib = find_lib("tk8")

    if tcl_lib:
        os.environ["TCL_LIBRARY"] = tcl_lib
    if tk_lib:
        os.environ["TK_LIBRARY"] = tk_lib

fix_tcl_tk_windows()

import tkinter as tk
import lib1 as lib

def create_gui():

    # Create the main window
    root = tk.Tk()
    root.title("PXP File Browser")
    windowsize = "1200x800"
    root.geometry(windowsize)

    # Create an instance of the maingui class
    gui = lib.maingui(root)
    gui.build_notebooks()

    # Start the GUI event loop
    root.mainloop()

if __name__ == "__main__":
    create_gui()