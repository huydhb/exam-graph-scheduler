import type { Overview } from './types';

const pairs = (list: string) => list.split(' ').map(item => { const [source, target] = item.split('-'); return { source, target }; });

/** Bộ Nhỏ: 10 môn, 18 cạnh, tô 3 ca (khớp Figma). Số liệu mẫu cho tới khi API sẵn sàng. */
const small: Overview = {
  subjects: 10, edges: 18, components: 1, colors_used: 3, algorithm: 'dsatur',
  nodes: [
    { id: 'M01', color_id: 1 }, { id: 'M02', color_id: 2 }, { id: 'M03', color_id: 0 }, { id: 'M04', color_id: 0 }, { id: 'M05', color_id: 2 },
    { id: 'M06', color_id: 1 }, { id: 'M07', color_id: 0 }, { id: 'M08', color_id: 1 }, { id: 'M09', color_id: 0 }, { id: 'M10', color_id: 2 },
  ],
  edge_list: pairs('M01-M04 M04-M06 M01-M03 M07-M08 M08-M09 M03-M06 M02-M04 M03-M05 M04-M10 M09-M10 M02-M07 M07-M10 M01-M02 M05-M06 M08-M10 M06-M10 M02-M08 M02-M06'),
};

/** Bộ Bẫy: đồ thị Crown 8 đỉnh, 12 cạnh; DSATUR tô được 2 ca. */
const crown: Overview = {
  subjects: 8, edges: 12, components: 1, colors_used: 2, algorithm: 'dsatur',
  nodes: ['A1', 'B1', 'A2', 'B2', 'A3', 'B3', 'A4', 'B4'].map(id => ({ id, color_id: id.startsWith('A') ? 0 : 1 })),
  edge_list: pairs('A1-B2 A1-B3 A1-B4 A2-B1 A2-B3 A2-B4 A3-B1 A3-B2 A3-B4 A4-B1 A4-B2 A4-B3'),
};

/** Các bộ còn lại tạm dùng đồ thị bộ Nhỏ. */
export function mockOverview(datasetId: string): Overview {
  return datasetId === 'counterexample' ? crown : small;
}
