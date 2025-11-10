import py_compile

def test_syntax():
    py_compile.compile('main.py', doraise=True)
