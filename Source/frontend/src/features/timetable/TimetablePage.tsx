import FeaturePlaceholder from '../../components/ui/FeaturePlaceholder';

export default function TimetablePage() {
  return <FeaturePlaceholder title="Lịch thi" description="Lịch thi hoàn chỉnh theo ngày, ca và phòng; môn đông sinh viên có thể dùng nhiều phòng."
    tasks={['Lưới lịch, đổi ca có kiểm tra trùng, cảnh báo thi dồn', 'Tra cứu theo MSSV, xuất Excel', 'Xuất lịch cá nhân .ics và mã QR']} />;
}
