import FeaturePlaceholder from '../../components/ui/FeaturePlaceholder';

export default function ExamSettingsPage() {
  return <FeaturePlaceholder title="Thiết lập kỳ thi" description="Cấu hình thời lượng các ca, giới hạn số ca, phòng thi và môn có ca cố định."
    tasks={['Giờ từng ca, ngày bắt đầu kỳ thi, số ca tối đa K', 'Danh sách phòng thi và sức chứa', 'Khóa môn vào ca cố định, cảnh báo ca chồng giờ']} />;
}
