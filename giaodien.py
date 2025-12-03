import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import json
import math
import copy
from collections import deque
import heapq

class Graph:
    def __init__(self, directed=False):
        self.adj_list = {}  # Danh sách kề
        self.vertices = {}  # Thông tin đỉnh (vị trí, tên, ...)
        self.edges = []     # Danh sách cạnh
        self.directed = directed
        self.next_vertex_id = 0
    
    def add_vertex(self, x, y, name=None):
        vertex_id = f"V{self.next_vertex_id}"
        self.next_vertex_id += 1
        if name is None:
            name = vertex_id
        self.vertices[vertex_id] = {'id': vertex_id, 'name': name, 'x': x, 'y': y}
        self.adj_list[vertex_id] = []
        return vertex_id
    
    def add_edge(self, u, v, weight=1):
        if u not in self.adj_list:
            self.adj_list[u] = []
        if v not in self.adj_list:
            self.adj_list[v] = []
        
        # Kiểm tra xem cạnh đã tồn tại chưa
        for edge in self.adj_list[u]:
            if edge[0] == v:
                return False
        
        self.adj_list[u].append((v, weight))
        self.edges.append((u, v, weight))
        
        if not self.directed:
            # Nếu vô hướng, thêm cạnh ngược lại
            self.adj_list[v].append((u, weight))
    
    def remove_vertex(self, vertex_id):
        if vertex_id in self.vertices:
            del self.vertices[vertex_id]
            del self.adj_list[vertex_id]
            
            # Xóa các cạnh liên quan đến đỉnh này
            for v in self.adj_list:
                self.adj_list[v] = [edge for edge in self.adj_list[v] if edge[0] != vertex_id]
            
            # Cập nhật danh sách cạnh
            self.edges = [edge for edge in self.edges if edge[0] != vertex_id and edge[1] != vertex_id]
            return True
        return False
    
    def remove_edge(self, u, v):
        if u in self.adj_list:
            self.adj_list[u] = [edge for edge in self.adj_list[u] if edge[0] != v]
        
        if not self.directed and v in self.adj_list:
            self.adj_list[v] = [edge for edge in self.adj_list[v] if edge[0] != u]
        
        # Cập nhật danh sách cạnh
        self.edges = [edge for edge in self.edges if not (edge[0] == u and edge[1] == v)]
        if not self.directed:
            self.edges = [edge for edge in self.edges if not (edge[0] == v and edge[1] == u)]
    
    def get_adjacency_matrix(self):
        vertices = list(self.vertices.keys())
        n = len(vertices)
        matrix = [[0] * n for _ in range(n)]
        vertex_index = {vertex: i for i, vertex in enumerate(vertices)}
        
        for u in self.adj_list:
            for v, weight in self.adj_list[u]:
                matrix[vertex_index[u]][vertex_index[v]] = weight
        
        return matrix, vertices
    
    def from_adjacency_matrix(self, matrix, vertices):
        self.vertices = {}
        self.adj_list = {}
        self.edges = []
        
        for i, vertex_id in enumerate(vertices):
            self.vertices[vertex_id] = {'id': vertex_id, 'name': vertex_id, 'x': 100 + i*50, 'y': 100 + i*30}
            self.adj_list[vertex_id] = []
        
        n = len(vertices)
        for i in range(n):
            for j in range(n):
                if matrix[i][j] != 0:
                    self.add_edge(vertices[i], vertices[j], matrix[i][j])
    
    def get_edge_list(self):
        return self.edges
    
    def from_edge_list(self, edges, vertices):
        self.vertices = vertices
        self.adj_list = {v: [] for v in vertices}
        self.edges = []
        
        for u, v, weight in edges:
            self.add_edge(u, v, weight)
    
    def bfs(self, start):
        if start not in self.vertices:
            return []
        
        visited = set()
        result = []
        queue = deque([start])
        
        while queue:
            vertex = queue.popleft()
            if vertex not in visited:
                visited.add(vertex)
                result.append(vertex)
                for neighbor, _ in self.adj_list[vertex]:
                    if neighbor not in visited:
                        queue.append(neighbor)
        
        return result
    
    def dfs(self, start):
        if start not in self.vertices:
            return []
        
        visited = set()
        result = []
        
        def dfs_helper(v):
            visited.add(v)
            result.append(v)
            for neighbor, _ in self.adj_list[v]:
                if neighbor not in visited:
                    dfs_helper(neighbor)
        
        dfs_helper(start)
        return result
    
    def shortest_path(self, start, end):
        if start not in self.vertices or end not in self.vertices:
            return None, float('inf')
        
        # Sử dụng Dijkstra cho đồ thị có trọng số
        distances = {vertex: float('inf') for vertex in self.vertices}
        previous = {vertex: None for vertex in self.vertices}
        distances[start] = 0
        
        pq = [(0, start)]
        
        while pq:
            current_distance, current_vertex = heapq.heappop(pq)
            
            if current_distance > distances[current_vertex]:
                continue
            
            if current_vertex == end:
                break
            
            for neighbor, weight in self.adj_list[current_vertex]:
                distance = current_distance + weight
                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous[neighbor] = current_vertex
                    heapq.heappush(pq, (distance, neighbor))
        
        if distances[end] == float('inf'):
            return None, float('inf')
        
        # Tái tạo đường đi
        path = []
        current = end
        while current is not None:
            path.append(current)
            current = previous[current]
        path.reverse()
        
        return path, distances[end]
    
    def is_bipartite(self):
        if not self.vertices:
            return True, {}, {}
        
        colors = {}  # 0 và 1 đại diện cho 2 màu
        set_a = []
        set_b = []
        
        for vertex in self.vertices:
            if vertex not in colors:
                colors[vertex] = 0
                set_a.append(vertex)
                
                queue = deque([vertex])
                while queue:
                    current = queue.popleft()
                    current_color = colors[current]
                    
                    for neighbor, _ in self.adj_list[current]:
                        if neighbor not in colors:
                            colors[neighbor] = 1 - current_color
                            if colors[neighbor] == 0:
                                set_a.append(neighbor)
                            else:
                                set_b.append(neighbor)
                            queue.append(neighbor)
                        elif colors[neighbor] == current_color:
                            return False, {}, {}
        
        return True, set_a, set_b
    
    def to_dict(self):
        return {
            'vertices': self.vertices,
            'edges': self.edges,
            'directed': self.directed,
            'next_vertex_id': self.next_vertex_id
        }
    
    def from_dict(self, data):
        self.vertices = data.get('vertices', {})
        self.edges = data.get('edges', [])
        self.directed = data.get('directed', False)
        self.next_vertex_id = data.get('next_vertex_id', 0)
        
        # Tái tạo danh sách kề
        self.adj_list = {v: [] for v in self.vertices}
        for u, v, weight in self.edges:
            self.adj_list[u].append((v, weight))
            if not self.directed:
                # Nếu vô hướng, thêm cạnh ngược lại
                if u not in self.adj_list:
                    self.adj_list[u] = []
                if v not in self.adj_list:
                    self.adj_list[v] = []
                self.adj_list[v].append((u, weight))


class GraphApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ứng dụng Quản lý và Phân tích Đồ thị")
        self.root.geometry("1200x700")
        
        # Khởi tạo đồ thị
        self.graph = Graph(directed=False)
        self.selected_vertex = None
        self.selected_edge = None
        self.mode = "add_vertex"  # Modes: add_vertex, add_edge, select, delete
        self.directed = False
        
        # Màu sắc
        self.colors = {
            'bg': '#f0f0f0',
            'canvas_bg': 'white',
            'vertex': '#4a86e8',
            'vertex_selected': '#ff9900',
            'edge': '#333333',
            'edge_selected': '#ff3300',
            'highlight': '#6aa84f',
            'text': '#000000'
        }
        
        # Thiết lập giao diện
        self.setup_ui()
        
        # Biến cho các thuật toán
        self.path_highlight = []
        self.visited_vertices = set()
        self.bipartite_sets = [[], []]
        
        # Vẽ lưới
        self.draw_grid()
    
    def setup_ui(self):
        # Frame chính
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Frame bên trái cho các chức năng
        left_frame = tk.Frame(main_frame, width=250, bg=self.colors['bg'])
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
        left_frame.pack_propagate(False)
        
        # Frame bên phải cho vẽ đồ thị
        right_frame = tk.Frame(main_frame, bg=self.colors['canvas_bg'])
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Canvas để vẽ đồ thị
        self.canvas = tk.Canvas(right_frame, bg=self.colors['canvas_bg'], highlightthickness=1, 
                                highlightbackground="#cccccc")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Sự kiện chuột trên canvas
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        
        # Tiêu đề ứng dụng
        title_label = tk.Label(left_frame, text="ĐỒ THỊ & THUẬT TOÁN", 
                               font=("Arial", 14, "bold"), bg=self.colors['bg'])
        title_label.pack(pady=10)
        
        # Phần chọn chế độ
        mode_frame = tk.LabelFrame(left_frame, text="Chế độ", font=("Arial", 10, "bold"), 
                                   bg=self.colors['bg'], padx=10, pady=10)
        mode_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Nút chọn chế độ
        tk.Button(mode_frame, text="Thêm đỉnh", command=lambda: self.set_mode("add_vertex"),
                  bg="#d9ead3", width=15).pack(pady=2)
        tk.Button(mode_frame, text="Thêm cạnh", command=lambda: self.set_mode("add_edge"),
                  bg="#d9ead3", width=15).pack(pady=2)
        tk.Button(mode_frame, text="Chọn/Di chuyển", command=lambda: self.set_mode("select"),
                  bg="#d9ead3", width=15).pack(pady=2)
        tk.Button(mode_frame, text="Xóa", command=lambda: self.set_mode("delete"),
                  bg="#f4cccc", width=15).pack(pady=2)
        
        # Phần loại đồ thị
        graph_type_frame = tk.LabelFrame(left_frame, text="Loại đồ thị", font=("Arial", 10, "bold"), 
                                         bg=self.colors['bg'], padx=10, pady=10)
        graph_type_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.directed_var = tk.BooleanVar(value=False)
        tk.Radiobutton(graph_type_frame, text="Vô hướng", variable=self.directed_var, 
                       value=False, command=self.toggle_directed, bg=self.colors['bg']).pack(anchor=tk.W)
        tk.Radiobutton(graph_type_frame, text="Có hướng", variable=self.directed_var, 
                       value=True, command=self.toggle_directed, bg=self.colors['bg']).pack(anchor=tk.W)
        
        # Phần thuật toán
        algo_frame = tk.LabelFrame(left_frame, text="Thuật toán", font=("Arial", 10, "bold"), 
                                   bg=self.colors['bg'], padx=10, pady=10)
        algo_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Button(algo_frame, text="BFS", command=self.run_bfs, bg="#c9daf8", width=15).pack(pady=2)
        tk.Button(algo_frame, text="DFS", command=self.run_dfs, bg="#c9daf8", width=15).pack(pady=2)
        tk.Button(algo_frame, text="Đường đi ngắn nhất", command=self.find_shortest_path, 
                  bg="#c9daf8", width=15).pack(pady=2)
        tk.Button(algo_frame, text="Kiểm tra 2 phía", command=self.check_bipartite, 
                  bg="#c9daf8", width=15).pack(pady=2)
        
        # Phần biểu diễn đồ thị
        rep_frame = tk.LabelFrame(left_frame, text="Biểu diễn đồ thị", font=("Arial", 10, "bold"), 
                                  bg=self.colors['bg'], padx=10, pady=10)
        rep_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Button(rep_frame, text="Ma trận kề", command=self.show_adj_matrix, 
                  bg="#d9d2e9", width=15).pack(pady=2)
        tk.Button(rep_frame, text="Danh sách kề", command=self.show_adj_list, 
                  bg="#d9d2e9", width=15).pack(pady=2)
        tk.Button(rep_frame, text="Danh sách cạnh", command=self.show_edge_list, 
                  bg="#d9d2e9", width=15).pack(pady=2)
        
        # Phần tệp
        file_frame = tk.LabelFrame(left_frame, text="Tệp", font=("Arial", 10, "bold"), 
                                   bg=self.colors['bg'], padx=10, pady=10)
        file_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Button(file_frame, text="Lưu đồ thị", command=self.save_graph, 
                  bg="#fff2cc", width=15).pack(pady=2)
        tk.Button(file_frame, text="Tải đồ thị", command=self.load_graph, 
                  bg="#fff2cc", width=15).pack(pady=2)
        tk.Button(file_frame, text="Đồ thị mẫu", command=self.create_sample_graph, 
                  bg="#fff2cc", width=15).pack(pady=2)
        tk.Button(file_frame, text="Xóa tất cả", command=self.clear_all, 
                  bg="#f4cccc", width=15).pack(pady=2)
        
        # Phần thông tin
        info_frame = tk.LabelFrame(left_frame, text="Thông tin", font=("Arial", 10, "bold"), 
                                   bg=self.colors['bg'], padx=10, pady=10)
        info_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        self.info_label = tk.Label(info_frame, text="Đỉnh: 0\nCạnh: 0", 
                                   justify=tk.LEFT, bg=self.colors['bg'])
        self.info_label.pack(anchor=tk.W)
        
        # Phần trọng số cạnh
        weight_frame = tk.LabelFrame(left_frame, text="Trọng số cạnh", font=("Arial", 10, "bold"), 
                                     bg=self.colors['bg'], padx=10, pady=10)
        weight_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Label(weight_frame, text="Trọng số mặc định:", bg=self.colors['bg']).pack(anchor=tk.W)
        self.default_weight = tk.StringVar(value="1")
        tk.Entry(weight_frame, textvariable=self.default_weight, width=10).pack(pady=(0, 5))
        
        # Phần điều khiển
        control_frame = tk.Frame(left_frame, bg=self.colors['bg'])
        control_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Button(control_frame, text="Làm mới", command=self.redraw_graph, 
                  bg="#d0e0e3", width=12).pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(control_frame, text="Xóa kết quả", command=self.clear_results, 
                  bg="#f4cccc", width=12).pack(side=tk.RIGHT)
    
    def draw_grid(self):
        """Vẽ lưới trên canvas"""
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width <= 1 or height <= 1:
            return
        
        # Xóa lưới cũ
        self.canvas.delete("grid")
        
        # Vẽ lưới
        grid_size = 20
        for x in range(0, width, grid_size):
            self.canvas.create_line(x, 0, x, height, fill="#f0f0f0", tags="grid")
        for y in range(0, height, grid_size):
            self.canvas.create_line(0, y, width, y, fill="#f0f0f0", tags="grid")
    
    def set_mode(self, mode):
        self.mode = mode
        messagebox.showinfo("Chế độ", f"Đã chuyển sang chế độ: {mode}")
    
    def toggle_directed(self):
        self.directed = self.directed_var.get()
        self.graph.directed = self.directed
        self.redraw_graph()
    
    def on_canvas_click(self, event):
        x, y = event.x, event.y
        
        if self.mode == "add_vertex":
            # Thêm đỉnh mới
            vertex_id = self.graph.add_vertex(x, y)
            self.redraw_graph()
            
        elif self.mode == "add_edge":
            # Chọn đỉnh đầu tiên để tạo cạnh
            vertex = self.find_vertex_at(x, y)
            if vertex:
                if self.selected_vertex is None:
                    self.selected_vertex = vertex
                    self.highlight_vertex(vertex)
                else:
                    # Tạo cạnh giữa hai đỉnh
                    try:
                        weight = float(self.default_weight.get())
                    except ValueError:
                        weight = 1.0
                    
                    self.graph.add_edge(self.selected_vertex, vertex, weight)
                    self.selected_vertex = None
                    self.redraw_graph()
        
        elif self.mode == "select":
            # Chọn đỉnh hoặc cạnh
            vertex = self.find_vertex_at(x, y)
            if vertex:
                self.selected_vertex = vertex
                self.selected_edge = None
            else:
                edge = self.find_edge_at(x, y)
                if edge:
                    self.selected_edge = edge
                    self.selected_vertex = None
                else:
                    self.selected_vertex = None
                    self.selected_edge = None
            self.redraw_graph()
        
        elif self.mode == "delete":
            # Xóa đỉnh hoặc cạnh
            vertex = self.find_vertex_at(x, y)
            if vertex:
                self.graph.remove_vertex(vertex)
                self.redraw_graph()
            else:
                edge = self.find_edge_at(x, y)
                if edge:
                    u, v = edge
                    self.graph.remove_edge(u, v)
                    self.redraw_graph()
    
    def on_canvas_drag(self, event):
        if self.mode == "select" and self.selected_vertex:
            # Di chuyển đỉnh
            self.graph.vertices[self.selected_vertex]['x'] = event.x
            self.graph.vertices[self.selected_vertex]['y'] = event.y
            self.redraw_graph()
    
    def on_canvas_release(self, event):
        if self.mode == "select" and self.selected_vertex:
            self.redraw_graph()
    
    def find_vertex_at(self, x, y):
        """Tìm đỉnh tại vị trí (x, y)"""
        for vertex_id, vertex_data in self.graph.vertices.items():
            vx, vy = vertex_data['x'], vertex_data['y']
            distance = math.sqrt((vx - x)**2 + (vy - y)**2)
            if distance <= 20:  # Bán kính đỉnh
                return vertex_id
        return None
    
    def find_edge_at(self, x, y):
        """Tìm cạnh tại vị trí (x, y)"""
        for edge in self.graph.edges:
            u, v, _ = edge
            if u in self.graph.vertices and v in self.graph.vertices:
                ux, uy = self.graph.vertices[u]['x'], self.graph.vertices[u]['y']
                vx, vy = self.graph.vertices[v]['x'], self.graph.vertices[v]['y']
                
                # Tính khoảng cách từ điểm đến đường thẳng
                if ux == vx and uy == vy:
                    continue
                
                # Vector từ u đến v
                dx = vx - ux
                dy = vy - uy
                
                # Vector từ u đến điểm
                px = x - ux
                py = y - uy
                
                # Tính hình chiếu
                dot = px * dx + py * dy
                len_sq = dx * dx + dy * dy
                param = dot / len_sq if len_sq != 0 else -1
                
                if param < 0:
                    closest_x, closest_y = ux, uy
                elif param > 1:
                    closest_x, closest_y = vx, vy
                else:
                    closest_x = ux + param * dx
                    closest_y = uy + param * dy
                
                distance = math.sqrt((x - closest_x)**2 + (y - closest_y)**2)
                
                if distance <= 5:  # Ngưỡng khoảng cách
                    return (u, v)
        return None
    
    def highlight_vertex(self, vertex_id):
        """Làm nổi bật một đỉnh"""
        self.canvas.delete("highlight")
        if vertex_id in self.graph.vertices:
            x = self.graph.vertices[vertex_id]['x']
            y = self.graph.vertices[vertex_id]['y']
            self.canvas.create_oval(x-25, y-25, x+25, y+25, outline=self.colors['highlight'], 
                                   width=2, tags="highlight")
    
    def redraw_graph(self):
        """Vẽ lại toàn bộ đồ thị"""
        self.canvas.delete("all")
        self.draw_grid()
        
        # Vẽ các cạnh
        for edge in self.graph.edges:
            u, v, weight = edge
            if u in self.graph.vertices and v in self.graph.vertices:
                x1, y1 = self.graph.vertices[u]['x'], self.graph.vertices[u]['y']
                x2, y2 = self.graph.vertices[v]['x'], self.graph.vertices[v]['y']
                
                # Màu cạnh
                edge_color = self.colors['edge']
                if self.selected_edge and (u == self.selected_edge[0] and v == self.selected_edge[1]):
                    edge_color = self.colors['edge_selected']
                elif (u, v) in self.path_highlight or (v, u) in self.path_highlight:
                    edge_color = self.colors['highlight']
                
                # Vẽ cạnh
                self.canvas.create_line(x1, y1, x2, y2, fill=edge_color, width=2, tags="edge")
                
                # Vẽ mũi tên cho đồ thị có hướng
                if self.graph.directed:
                    # Tính vector hướng
                    dx = x2 - x1
                    dy = y2 - y1
                    length = math.sqrt(dx*dx + dy*dy)
                    if length > 0:
                        # Điểm bắt đầu mũi tên (cách đỉnh đích 20px)
                        arrow_start_x = x2 - (dx/length) * 20
                        arrow_start_y = y2 - (dy/length) * 20
                        
                        # Vector vuông góc
                        perp_dx = -dy / length * 8
                        perp_dy = dx / length * 8
                        
                        # Tạo mũi tên
                        arrow_points = [
                            x2, y2,
                            arrow_start_x + perp_dx, arrow_start_y + perp_dy,
                            arrow_start_x - perp_dx, arrow_start_y - perp_dy
                        ]
                        self.canvas.create_polygon(arrow_points, fill=edge_color, outline=edge_color, tags="edge")
                
                # Hiển thị trọng số
                mid_x = (x1 + x2) / 2
                mid_y = (y1 + y2) / 2
                
                # Dịch chuyển một chút để không bị trùng với cạnh
                offset_x = (y1 - y2) / 30
                offset_y = (x2 - x1) / 30
                
                self.canvas.create_text(mid_x + offset_x, mid_y + offset_y, 
                                       text=str(weight), fill=self.colors['text'],
                                       font=("Arial", 10, "bold"), tags="edge")
        
        # Vẽ các đỉnh
        for vertex_id, vertex_data in self.graph.vertices.items():
            x, y = vertex_data['x'], vertex_data['y']
            name = vertex_data['name']
            
            # Màu đỉnh
            vertex_color = self.colors['vertex']
            if vertex_id == self.selected_vertex:
                vertex_color = self.colors['vertex_selected']
            elif vertex_id in self.visited_vertices:
                vertex_color = self.colors['highlight']
            elif vertex_id in self.bipartite_sets[0]:
                vertex_color = "#e06666"  # Đỏ
            elif vertex_id in self.bipartite_sets[1]:
                vertex_color = "#6d9eeb"  # Xanh
            
            # Vẽ đỉnh
            self.canvas.create_oval(x-20, y-20, x+20, y+20, fill=vertex_color, 
                                   outline="#333333", width=2, tags="vertex")
            self.canvas.create_text(x, y, text=name, fill="white", 
                                   font=("Arial", 10, "bold"), tags="vertex")
        
        # Cập nhật thông tin
        self.update_info()
    
    def update_info(self):
        """Cập nhật thông tin đồ thị"""
        vertex_count = len(self.graph.vertices)
        edge_count = len(self.graph.edges)
        graph_type = "Có hướng" if self.graph.directed else "Vô hướng"
        self.info_label.config(text=f"Đỉnh: {vertex_count}\nCạnh: {edge_count}\nLoại: {graph_type}")
    
    def run_bfs(self):
        """Chạy thuật toán BFS"""
        if not self.graph.vertices:
            messagebox.showwarning("Cảnh báo", "Đồ thị trống!")
            return
        
        # Hộp thoại chọn đỉnh bắt đầu
        start_vertex = self.ask_for_vertex("Chọn đỉnh bắt đầu cho BFS:")
        if not start_vertex:
            return
        
        # Thực hiện BFS
        bfs_result = self.graph.bfs(start_vertex)
        
        # Hiển thị kết quả
        result_str = "BFS: " + " → ".join(bfs_result)
        messagebox.showinfo("Kết quả BFS", result_str)
        
        # Đánh dấu các đỉnh đã duyệt
        self.visited_vertices = set(bfs_result)
        self.redraw_graph()
    
    def run_dfs(self):
        """Chạy thuật toán DFS"""
        if not self.graph.vertices:
            messagebox.showwarning("Cảnh báo", "Đồ thị trống!")
            return
        
        # Hộp thoại chọn đỉnh bắt đầu
        start_vertex = self.ask_for_vertex("Chọn đỉnh bắt đầu cho DFS:")
        if not start_vertex:
            return
        
        # Thực hiện DFS
        dfs_result = self.graph.dfs(start_vertex)
        
        # Hiển thị kết quả
        result_str = "DFS: " + " → ".join(dfs_result)
        messagebox.showinfo("Kết quả DFS", result_str)
        
        # Đánh dấu các đỉnh đã duyệt
        self.visited_vertices = set(dfs_result)
        self.redraw_graph()
    
    def find_shortest_path(self):
        """Tìm đường đi ngắn nhất"""
        if len(self.graph.vertices) < 2:
            messagebox.showwarning("Cảnh báo", "Cần ít nhất 2 đỉnh để tìm đường đi!")
            return
        
        # Hộp thoại chọn đỉnh đầu và cuối
        start_vertex = self.ask_for_vertex("Chọn đỉnh bắt đầu:")
        if not start_vertex:
            return
        
        end_vertex = self.ask_for_vertex("Chọn đỉnh đích:")
        if not end_vertex:
            return
        
        # Tìm đường đi ngắn nhất
        path, distance = self.graph.shortest_path(start_vertex, end_vertex)
        
        # Hiển thị kết quả
        if path:
            result_str = f"Đường đi ngắn nhất từ {start_vertex} đến {end_vertex}:\n"
            result_str += " → ".join(path) + f"\nTổng trọng số: {distance}"
            messagebox.showinfo("Đường đi ngắn nhất", result_str)
            
            # Làm nổi bật đường đi
            self.path_highlight = [(path[i], path[i+1]) for i in range(len(path)-1)]
            self.redraw_graph()
        else:
            messagebox.showinfo("Đường đi ngắn nhất", f"Không có đường đi từ {start_vertex} đến {end_vertex}")
    
    def check_bipartite(self):
        """Kiểm tra xem đồ thị có phải là 2 phía không"""
        if not self.graph.vertices:
            messagebox.showwarning("Cảnh báo", "Đồ thị trống!")
            return
        
        is_bipartite, set_a, set_b = self.graph.is_bipartite()
        
        if is_bipartite:
            result_str = "Đồ thị là đồ thị 2 phía!\n\n"
            result_str += f"Tập A ({len(set_a)} đỉnh): {', '.join(set_a)}\n"
            result_str += f"Tập B ({len(set_b)} đỉnh): {', '.join(set_b)}"
            messagebox.showinfo("Kiểm tra đồ thị 2 phía", result_str)
            
            # Đánh dấu các tập
            self.bipartite_sets = [set_a, set_b]
            self.redraw_graph()
        else:
            messagebox.showinfo("Kiểm tra đồ thị 2 phía", "Đồ thị KHÔNG phải là đồ thị 2 phía!")
            self.bipartite_sets = [[], []]
            self.redraw_graph()
    
    def show_adj_matrix(self):
        """Hiển thị ma trận kề"""
        if not self.graph.vertices:
            messagebox.showwarning("Cảnh báo", "Đồ thị trống!")
            return
        
        matrix, vertices = self.graph.get_adjacency_matrix()
        
        # Tạo cửa sổ mới
        matrix_window = tk.Toplevel(self.root)
        matrix_window.title("Ma trận kề")
        matrix_window.geometry("600x400")
        
        # Tạo frame với thanh cuộn
        frame = tk.Frame(matrix_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Thanh cuộn
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Text widget để hiển thị ma trận
        text_widget = tk.Text(frame, wrap=tk.NONE, yscrollcommand=scrollbar.set)
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)
        
        # Định dạng ma trận
        text_widget.insert(tk.END, "Ma trận kề:\n\n")
        
        # Header (tên đỉnh)
        header = "     " + "  ".join(f"{v:>5}" for v in vertices)
        text_widget.insert(tk.END, header + "\n")
        
        # Dữ liệu ma trận
        for i, vertex in enumerate(vertices):
            row = f"{vertex:>3}: " + "  ".join(f"{val:>5}" for val in matrix[i])
            text_widget.insert(tk.END, row + "\n")
        
        text_widget.config(state=tk.DISABLED)
    
    def show_adj_list(self):
        """Hiển thị danh sách kề"""
        if not self.graph.vertices:
            messagebox.showwarning("Cảnh báo", "Đồ thị trống!")
            return
        
        # Tạo cửa sổ mới
        list_window = tk.Toplevel(self.root)
        list_window.title("Danh sách kề")
        list_window.geometry("400x500")
        
        # Tạo frame với thanh cuộn
        frame = tk.Frame(list_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Thanh cuộn
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Listbox để hiển thị danh sách kề
        listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=("Courier", 10))
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        # Thêm danh sách kề vào listbox
        listbox.insert(tk.END, "Danh sách kề:")
        listbox.insert(tk.END, "")
        
        for vertex in self.graph.vertices:
            neighbors = self.graph.adj_list.get(vertex, [])
            neighbor_str = ", ".join([f"{v}({w})" for v, w in neighbors])
            listbox.insert(tk.END, f"{vertex}: {neighbor_str}")
    
    def show_edge_list(self):
        """Hiển thị danh sách cạnh"""
        if not self.graph.edges:
            messagebox.showwarning("Cảnh báo", "Đồ thị không có cạnh!")
            return
        
        # Tạo cửa sổ mới
        edge_window = tk.Toplevel(self.root)
        edge_window.title("Danh sách cạnh")
        edge_window.geometry("400x500")
        
        # Tạo frame với thanh cuộn
        frame = tk.Frame(edge_window)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Thanh cuộn
        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Listbox để hiển thị danh sách cạnh
        listbox = tk.Listbox(frame, yscrollcommand=scrollbar.set, font=("Courier", 10))
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        # Thêm danh sách cạnh vào listbox
        listbox.insert(tk.END, "Danh sách cạnh:")
        listbox.insert(tk.END, "")
        
        for i, (u, v, w) in enumerate(self.graph.edges):
            direction = "→" if self.graph.directed else "—"
            listbox.insert(tk.END, f"{i+1}. {u} {direction} {v} (trọng số: {w})")
    
    def save_graph(self):
        """Lưu đồ thị vào tệp JSON"""
        if not self.graph.vertices:
            messagebox.showwarning("Cảnh báo", "Không có gì để lưu!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                graph_data = self.graph.to_dict()
                with open(filename, 'w') as f:
                    json.dump(graph_data, f, indent=2)
                messagebox.showinfo("Thành công", f"Đã lưu đồ thị vào {filename}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể lưu tệp: {e}")
    
    def load_graph(self):
        """Tải đồ thị từ tệp JSON"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r') as f:
                    graph_data = json.load(f)
                
                self.graph.from_dict(graph_data)
                self.directed_var.set(self.graph.directed)
                self.directed = self.graph.directed
                self.clear_results()
                self.redraw_graph()
                messagebox.showinfo("Thành công", f"Đã tải đồ thị từ {filename}")
            except Exception as e:
                messagebox.showerror("Lỗi", f"Không thể tải tệp: {e}")
    
    def create_sample_graph(self):
        """Tạo một đồ thị mẫu"""
        # Xóa đồ thị hiện tại
        self.graph = Graph(directed=self.directed)
        self.clear_results()
        
        # Thêm các đỉnh
        vertices = []
        for i in range(6):
            x = 200 + 150 * math.cos(2 * math.pi * i / 6)
            y = 200 + 150 * math.sin(2 * math.pi * i / 6)
            vertex_id = self.graph.add_vertex(x, y, f"V{i}")
            vertices.append(vertex_id)
        
        # Thêm các cạnh
        edges = [
            (0, 1, 4), (0, 2, 2), (1, 2, 1), (1, 3, 5),
            (2, 3, 8), (2, 4, 10), (3, 4, 2), (3, 5, 6), (4, 5, 3)
        ]
        
        for u, v, w in edges:
            self.graph.add_edge(vertices[u], vertices[v], w)
        
        self.redraw_graph()
        messagebox.showinfo("Đồ thị mẫu", "Đã tạo đồ thị mẫu với 6 đỉnh và 9 cạnh")
    
    def clear_all(self):
        """Xóa toàn bộ đồ thị"""
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn xóa toàn bộ đồ thị?"):
            self.graph = Graph(directed=self.directed)
            self.clear_results()
            self.redraw_graph()
    
    def clear_results(self):
        """Xóa các kết quả thuật toán"""
        self.selected_vertex = None
        self.selected_edge = None
        self.path_highlight = []
        self.visited_vertices = set()
        self.bipartite_sets = [[], []]
    
    def ask_for_vertex(self, prompt):
        """Hiển thị hộp thoại chọn đỉnh"""
        if not self.graph.vertices:
            return None
        
        vertices = list(self.graph.vertices.keys())
        
        # Tạo cửa sổ chọn đỉnh
        vertex_window = tk.Toplevel(self.root)
        vertex_window.title("Chọn đỉnh")
        vertex_window.geometry("300x150")
        
        tk.Label(vertex_window, text=prompt, font=("Arial", 10)).pack(pady=10)
        
        selected_vertex = tk.StringVar(value=vertices[0] if vertices else "")
        
        combobox = ttk.Combobox(vertex_window, textvariable=selected_vertex, values=vertices, state="readonly")
        combobox.pack(pady=10)
        
        result = []
        
        def on_ok():
            result.append(selected_vertex.get())
            vertex_window.destroy()
        
        def on_cancel():
            vertex_window.destroy()
        
        tk.Button(vertex_window, text="OK", command=on_ok, width=10).pack(side=tk.LEFT, padx=20, pady=20)
        tk.Button(vertex_window, text="Hủy", command=on_cancel, width=10).pack(side=tk.RIGHT, padx=20, pady=20)
        
        vertex_window.transient(self.root)
        vertex_window.grab_set()
        self.root.wait_window(vertex_window)
        
        return result[0] if result else None


def main():
    root = tk.Tk()
    app = GraphApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()