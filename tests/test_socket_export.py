import pathlib
import sys
import unittest
from types import SimpleNamespace


class TestSocketExport(unittest.TestCase):
    def test_evaluate_at_index_input_references(self):
        """Use stable identifiers for links, defaults, and hidden sockets."""
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
        import bpy
        from NodeToPython.export.geometry.exporter import GeometryNodesExporter

        tree = bpy.data.node_groups.new("Socket export test", "GeometryNodeTree")
        self.addCleanup(bpy.data.node_groups.remove, tree)
        source = tree.nodes.new("ShaderNodeValue")
        field = tree.nodes.new("GeometryNodeFieldAtIndex")
        inputs = {socket.identifier: socket for socket in field.inputs}
        tree.links.new(source.outputs[0], inputs["Value"])
        inputs["Index"].default_value = 7
        inputs["Index"].hide = True

        lines = []
        exporter = GeometryNodesExporter.__new__(GeometryNodesExporter)
        exporter._operator = SimpleNamespace(
            _inner_indent_level=0,
            _set_unavailable_defaults=False,
            _write=lambda line, indent=-1: lines.append(line),
        )
        exporter._node_vars = {field: "field", source: "source"}
        exporter._node_tree_vars = {tree: "tree"}
        exporter._write_after_links = []
        exporter._set_input_defaults(field)
        exporter._init_links(tree)
        exporter._hide_hidden_sockets(field)

        script = "\n".join(lines)
        self.assertEqual(script.count('socket.identifier == "Index"'), 2)
        self.assertEqual(script.count('socket.identifier == "Value"'), 1)
        self.assertIn(".outputs[0]", script)
