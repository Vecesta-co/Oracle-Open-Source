/* 
# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝
*/

import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';

interface Node extends d3.SimulationNodeDatum {
  id: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  label: string;
}

interface Edge extends d3.SimulationLinkDatum<Node> {
  source: string;
  target: string;
}

interface AgentGraphProps {
  nodes: Node[];
  edges: Edge[];
}

/**
 * AgentGraph component for real-time DAG visualization.
 */
export const AgentGraph: React.FC<AgentGraphProps> = ({ nodes, edges }) => {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!svgRef.current) return;

    const width = 800;
    const height = 400;

    const svg = d3.select(svgRef.current)
      .attr('viewBox', [0, 0, width, height])
      .style('width', '100%')
      .style('height', 'auto');

    svg.selectAll('*').remove();

    // Arrows definition
    svg.append('defs').append('marker')
      .attr('id', 'arrow')
      .attr('viewBox', '0 -5 10 10')
      .attr('refX', 20)
      .attr('refY', 0)
      .attr('markerWidth', 6)
      .attr('markerHeight', 6)
      .attr('orient', 'auto')
      .append('path')
      .attr('d', 'M0,-5L10,0L0,5')
      .attr('fill', '#333');

    const simulation = d3.forceSimulation<Node>(nodes)
      .force('link', d3.forceLink<Node, Edge>(edges).id(d => d.id).distance(100))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2));

    const link = svg.append('g')
      .selectAll('line')
      .data(edges)
      .join('line')
      .attr('stroke', '#1F1F1F')
      .attr('stroke-width', 2)
      .attr('marker-end', 'url(#arrow)');

    const node = svg.append('g')
      .selectAll('g')
      .data(nodes)
      .join('g')
      .call(d3.drag<SVGGElement, Node>()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended));

    node.append('circle')
      .attr('r', 12)
      .attr('fill', d => {
        switch (d.status) {
          case 'completed': return '#22c55e';
          case 'running': return '#6C63FF';
          case 'failed': return '#ef4444';
          default: return '#1F1F1F';
        }
      })
      .attr('stroke', d => d.status === 'running' ? '#6C63FF' : 'none')
      .attr('class', d => d.status === 'running' ? 'running-agent' : '');

    node.append('text')
      .text(d => d.label)
      .attr('x', 18)
      .attr('y', 4)
      .attr('fill', '#AAA')
      .style('font-size', '12px')
      .style('font-weight', '500');

    simulation.on('tick', () => {
      link
        .attr('x1', d => (d.source as any).x)
        .attr('y1', d => (d.source as any).y)
        .attr('x2', d => (d.target as any).x)
        .attr('y2', d => (d.target as any).y);

      node
        .attr('transform', d => `translate(${d.x},${d.y})`);
    });

    function dragstarted(event: any) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      event.subject.fx = event.subject.x;
      event.subject.fy = event.subject.y;
    }

    function dragged(event: any) {
      event.subject.fx = event.x;
      event.subject.fy = event.y;
    }

    function dragended(event: any) {
      if (!event.active) simulation.alphaTarget(0);
      event.subject.fx = null;
      event.subject.fy = null;
    }

    return () => simulation.stop();
  }, [nodes, edges]);

  return (
    <div className="oracle-glass rounded-xl p-4 indigo-glow overflow-hidden">
      <svg ref={svgRef}></svg>
    </div>
  );
};
