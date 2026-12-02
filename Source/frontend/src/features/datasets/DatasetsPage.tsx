import { courses } from '../../mocks/dataset';

export default function DatasetsPage() {
  return <section className="panel"><h2>Môn học minh họa</h2>
    <p>Danh sách mẫu phục vụ dựng giao diện. Nhập Excel và chỉnh sửa sẽ được bổ sung.</p>
    <div className="table-scroll"><table><caption>6 môn học trong dữ liệu mẫu</caption>
      <thead><tr><th scope="col">Mã môn</th><th scope="col">Tên môn học</th><th scope="col">Số sinh viên</th></tr></thead>
      <tbody>{courses.map(course => <tr key={course.id}><td><code>{course.id}</code></td><td>{course.name}</td><td>{course.student_count}</td></tr>)}</tbody>
    </table></div>
  </section>;
}
