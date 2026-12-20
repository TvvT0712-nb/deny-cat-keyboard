import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import main

class TestEntry(unittest.TestCase):
    def test_render_size_mode(self):
        img = main.render()
        self.assertEqual(img.size, (1024, 1024))
        self.assertEqual(img.mode, "RGB")
    def test_deterministic(self):
        self.assertEqual(main.render().tobytes(), main.render().tobytes())
    def test_not_blank_and_contrast(self):
        img = main.render().resize((64, 64))
        colors = img.getcolors(64 * 64)
        self.assertGreater(len(colors), 40)
    def test_gate_size(self):
        import io
        buf = io.BytesIO(); main.render().save(buf, format="PNG", optimize=True)
        self.assertLessEqual(buf.tell(), 1048576)
if __name__ == "__main__":
    unittest.main()
