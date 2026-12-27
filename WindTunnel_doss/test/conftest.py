import pytest # type: ignore
class FakeCanvas:
    def __init__(self, width=640, height=360):
        self._width = width
        self._height = height
        self.lines = {}      
        self.images = []
        self._next_id = 1
        self.bindings = []

    def winfo_width(self):
        return self._width

    def winfo_height(self):
        return self._height

    def create_line(self, x1, y1, x2, y2, **kwargs):
        ident = self._next_id
        self._next_id += 1
        tags = kwargs.get("tags", ())
        self.lines[ident] = {"coords": (x1, y1, x2, y2), "tags": tags}
        return ident

    def coords(self, ident, x1, y1, x2, y2):
        if ident in self.lines:
            self.lines[ident]["coords"] = (x1, y1, x2, y2)

    def create_image(self, x, y, anchor=None, image=None):
        self.images.append((x, y, anchor, image))
        return len(self.images)

    def tag_raise(self, tag):
        pass

    def bind(self, event, callback):
        self.bindings.append((event, callback))

    def find_closest(self, x, y):
        if not self.lines:
            return ()
        return (next(iter(self.lines.keys())),)

    def gettags(self, ident):
        if ident in self.lines:
            return self.lines[ident]["tags"]
        return ()

@pytest.fixture
def fake_canvas():
    return FakeCanvas()