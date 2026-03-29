from cx_Freeze import setup, Executable

setup(
    name='Performance Report Generator',
    version='2.0',
    executables=[Executable('main.py', base='Win32GUI', target_name='prg.exe')]
)
