import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import scenes
from svg import to_svg
from terminal import frame, to_text


class SceneTest(unittest.TestCase):
    def test_cells_fit_and_do_not_overlap(self):
        allowed = {*scenes.COLORS, "eye", "nose", "mouth"}
        for name, scene in scenes.SCENES.items():
            for number, row in enumerate(scene()[0]):
                position = 0
                for column, text, color in row:
                    with self.subTest(scene=name, row=number, text=text):
                        self.assertIn(color, allowed)
                        self.assertGreaterEqual(column, position)
                        position = column + len(text)
                        self.assertLessEqual(position, scenes.WIDTH)

    def test_tree_gets_wider(self):
        lengths = [len(command) for command in scenes.TREE]
        self.assertEqual(lengths, sorted(set(lengths)))

    def test_terminal_frames_keep_their_size_and_move(self):
        for name in scenes.SCENES:
            frames = [frame(name, step / 10) for step in range(0, 300, 3)]
            for grid in frames:
                self.assertEqual({len(row) for row in grid}, {scenes.WIDTH})
            self.assertGreater(len({to_text(grid) for grid in frames}), 90)

    def test_every_css_animation_exists(self):
        for name in scenes.SCENES:
            svg = to_svg(name)
            defined = set(re.findall(r"@keyframes (\w+)", svg))
            used = set(re.findall(r"animation:(\w+) ", svg))
            self.assertEqual(used - defined, set())

    def test_committed_images_are_current(self):
        for name in scenes.SCENES:
            svg = to_svg(name)
            ET.fromstring(svg)
            path = Path(__file__).parent / "images" / f"{name}.svg"
            self.assertEqual(path.read_bytes().decode("utf-8"), svg)


if __name__ == "__main__":
    unittest.main()
