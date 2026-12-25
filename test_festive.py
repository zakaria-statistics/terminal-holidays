import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import festive


class SceneTest(unittest.TestCase):
    def test_cells_fit_and_do_not_overlap(self):
        for name, scene in festive.SCENES.items():
            for number, row in enumerate(scene()):
                position = 0
                for column, text, style in row:
                    with self.subTest(scene=name, row=number, text=text):
                        self.assertIn(style, festive.STYLES)
                        self.assertGreaterEqual(column, position)
                        position = column + len(text)
                        self.assertLessEqual(position, festive.WIDTH)

    def test_tree_gets_wider(self):
        lengths = [len(command) for command in festive.TREE]
        self.assertEqual(lengths, sorted(set(lengths)))

    def test_committed_images_are_current(self):
        for name, scene in festive.SCENES.items():
            svg = festive.to_svg(scene(), festive.TITLES[name])
            ET.fromstring(svg)
            path = Path(__file__).parent / "images" / f"{name}.svg"
            self.assertEqual(path.read_text(encoding="utf-8"), svg)


if __name__ == "__main__":
    unittest.main()
