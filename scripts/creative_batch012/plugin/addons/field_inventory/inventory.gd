@tool
extends RefCounted
## Scene-local inspection, independent of editor UI. Counts mesh vertices, not draw calls.
static func summarise(root: Node) -> Dictionary:
	var stats := {"nodes": 0, "mesh_instances": 0, "surfaces": 0, "vertices": 0}
	if root == null:
		return stats
	var queue: Array[Node] = [root]
	while not queue.is_empty():
		var node: Node = queue.pop_back()
		stats["nodes"] += 1
		if node is MeshInstance3D and node.mesh != null:
			stats["mesh_instances"] += 1
			for index in node.mesh.get_surface_count():
				stats["surfaces"] += 1
				var arrays: Array = node.mesh.surface_get_arrays(index)
				if arrays.size() > Mesh.ARRAY_VERTEX and arrays[Mesh.ARRAY_VERTEX] != null:
					stats["vertices"] += arrays[Mesh.ARRAY_VERTEX].size()
		for child in node.get_children():
			queue.append(child)
	return stats
