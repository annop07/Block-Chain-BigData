# filepath: app/utils.py
import networkx as nx
from pyvis.network import Network
import pandas as pd

def generate_graph_html(labeled_df, edges_df, target_tx_ids, output_path='app/graph.html', max_nodes=2000):
    """
    สร้างกราฟจากรายการ tx_ids หลายตัว (Cluster Visualization)
    """
    print(f"Generating graph for {len(target_tx_ids)} transactions and their neighbors...")
    
    # 1. สร้าง Graph ใหญ่ก่อน (เฉพาะ Edge ที่มี)
    # ใช้ nx.from_pandas_edgelist จะเร็วกว่า add ทีละตัว
    G = nx.from_pandas_edgelist(
        edges_df, 
        source='txId1', 
        target='txId2', 
        create_using=nx.DiGraph()
    )
    
    # 2. รวบรวม Node ที่จะวาด (Target + Neighbors)
    nodes_to_draw = set()
    
    # แปลงเป็น set เพื่อความเร็วในการค้นหา
    all_graph_nodes = set(G.nodes())
    
    for tx_id in target_tx_ids:
        if tx_id in all_graph_nodes:
            nodes_to_draw.add(tx_id)
            # เพิ่มเพื่อนบ้าน (Neighbor) ทั้งขาเข้าและขาออก
            # neighbors() = outgoing, predecessors() = incoming
            try:
                nodes_to_draw.update(G.neighbors(tx_id))
                nodes_to_draw.update(G.predecessors(tx_id))
            except Exception:
                pass
    
    # ถ้าโหนดเยอะเกินไป ตัดออกบ้างเพื่อไม่ให้คอมค้าง
    if len(nodes_to_draw) > max_nodes:
        print(f"Warning: Too many nodes ({len(nodes_to_draw)}). Limiting to {max_nodes}...")
        nodes_to_draw = set(list(nodes_to_draw)[:max_nodes])

    # สร้าง Subgraph
    sub_G = G.subgraph(nodes_to_draw)
    print(f"Graph stats: {sub_G.number_of_nodes()} nodes, {sub_G.number_of_edges()} edges")
    
    # 3. ตั้งค่า PyVis
    net = Network(height='750px', width='100%', bgcolor='#222222', font_color='white')
    net.force_atlas_2based() # ใช้ Physics แบบแรงดึงดูด (สวยและกระจายตัวดี)
    
    # เตรียมตาราง Feature เพื่อ map สี
    # แปลงให้ค้นหาง่าย
    class_map = pd.Series(labeled_df['target'].values, index=labeled_df['txId']).to_dict()
    
    # 4. วาด Node
    for node in sub_G.nodes():
        node_class = class_map.get(node, -1) # -1 คือ Unknown/Not in feature list
        
        if node_class == 1:
            color = '#ff4d4d' # แดง (Fraud)
            size = 25
            label = f"Fraud ({node})"
        elif node_class == 0:
            color = '#00cc66' # เขียว (Licit)
            size = 15
            label = f"Licit ({node})"
        else:
            color = '#666666' # เทา (Unknown)
            size = 10
            label = str(node)
            
        net.add_node(str(node), label=label, title=label, color=color, size=size)

    # 5. วาด Edge
    for edge in sub_G.edges():
        net.add_edge(str(edge[0]), str(edge[1]), color='rgba(255,255,255,0.3)') # เส้นสีขาวจางๆ

    # เพิ่มปุ่มควบคุม Physics
    net.show_buttons(filter_=['physics'])
    
    # Save
    net.save_graph(output_path)
    print(f"Graph saved to {output_path}")