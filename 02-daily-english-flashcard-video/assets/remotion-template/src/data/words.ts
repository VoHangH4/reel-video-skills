export type Accent = 'US' | 'UK';

export type WordEntry = {
  word: string;
  slug: string;
  partOfSpeech: string;
  ipa: Record<Accent, string>;
  meaning: string;
  example: string;
  translation: string;
  emoji: string;
  visualLabel: string;
  image?: string;
  imageFocus?: string;
  colors: [string, string];
};

export const words: WordEntry[] = [
  {
    word: 'resilient', slug: 'resilient', partOfSpeech: 'adjective',
    ipa: {US: '/rɪˈzɪliənt/', UK: '/rɪˈzɪliənt/'},
    meaning: 'kiên cường, nhanh chóng phục hồi',
    example: 'Children are often more resilient than we expect.',
    translation: 'Trẻ em thường kiên cường hơn chúng ta nghĩ.',
    emoji: '🌱', visualLabel: 'Vươn lên sau thử thách', image: 'images/words/resilient-v2.png', imageFocus: 'center 72%', colors: ['#4C1D95', '#7C3AED'],
  },
  {
    word: 'curious', slug: 'curious', partOfSpeech: 'adjective',
    ipa: {US: '/ˈkjʊriəs/', UK: '/ˈkjʊəriəs/'},
    meaning: 'tò mò, ham tìm hiểu',
    example: 'She is curious about how the machine works.',
    translation: 'Cô ấy tò mò về cách chiếc máy hoạt động.',
    emoji: '🔎', visualLabel: 'Luôn đặt câu hỏi', image: 'images/words/curious-v2.png', imageFocus: 'center 68%', colors: ['#0F4C5C', '#0891B2'],
  },
  {
    word: 'achieve', slug: 'achieve', partOfSpeech: 'verb',
    ipa: {US: '/əˈtʃiːv/', UK: '/əˈtʃiːv/'},
    meaning: 'đạt được, hoàn thành',
    example: 'Small steps can help you achieve a big goal.',
    translation: 'Những bước nhỏ có thể giúp bạn đạt mục tiêu lớn.',
    emoji: '🏆', visualLabel: 'Chạm tới mục tiêu', image: 'images/words/achieve-v2.png', imageFocus: 'center 62%', colors: ['#78350F', '#D97706'],
  },
  {
    word: 'confident', slug: 'confident', partOfSpeech: 'adjective',
    ipa: {US: '/ˈkɑːnfɪdənt/', UK: '/ˈkɒnfɪdənt/'},
    meaning: 'tự tin, chắc chắn',
    example: 'He feels confident before the presentation.',
    translation: 'Anh ấy cảm thấy tự tin trước bài thuyết trình.',
    emoji: '✨', visualLabel: 'Tin vào chính mình', colors: ['#BE185D', '#EC4899'],
  },
  {
    word: 'generous', slug: 'generous', partOfSpeech: 'adjective',
    ipa: {US: '/ˈdʒenərəs/', UK: '/ˈdʒenərəs/'},
    meaning: 'hào phóng, rộng lượng',
    example: 'It was generous of her to share her lunch.',
    translation: 'Cô ấy thật rộng lượng khi chia sẻ bữa trưa.',
    emoji: '🎁', visualLabel: 'Chia sẻ niềm vui', colors: ['#047857', '#10B981'],
  },
  {
    word: 'focus', slug: 'focus', partOfSpeech: 'verb',
    ipa: {US: '/ˈfoʊkəs/', UK: '/ˈfəʊkəs/'},
    meaning: 'tập trung',
    example: 'Please focus on one task at a time.',
    translation: 'Hãy tập trung vào từng nhiệm vụ một.',
    emoji: '🎯', visualLabel: 'Một mục tiêu mỗi lần', colors: ['#1D4ED8', '#3B82F6'],
  },
  {
    word: 'grateful', slug: 'grateful', partOfSpeech: 'adjective',
    ipa: {US: '/ˈɡreɪtfəl/', UK: '/ˈɡreɪtfəl/'},
    meaning: 'biết ơn, cảm kích',
    example: 'I am grateful for your support.',
    translation: 'Tôi biết ơn sự hỗ trợ của bạn.',
    emoji: '🙏', visualLabel: 'Trân trọng điều tốt đẹp', colors: ['#7C2D12', '#F97316'],
  },
  {
    word: 'improve', slug: 'improve', partOfSpeech: 'verb',
    ipa: {US: '/ɪmˈpruːv/', UK: '/ɪmˈpruːv/'},
    meaning: 'cải thiện, tiến bộ',
    example: 'Practice every day to improve your English.',
    translation: 'Hãy luyện tập mỗi ngày để cải thiện tiếng Anh.',
    emoji: '📈', visualLabel: 'Tốt hơn mỗi ngày', colors: ['#166534', '#22C55E'],
  },
  {
    word: 'opportunity', slug: 'opportunity', partOfSpeech: 'noun',
    ipa: {US: '/ˌɑːpərˈtuːnəti/', UK: '/ˌɒpəˈtjuːnəti/'},
    meaning: 'cơ hội, thời cơ',
    example: 'This course is a great opportunity to learn.',
    translation: 'Khóa học này là một cơ hội tuyệt vời để học hỏi.',
    emoji: '🚪', visualLabel: 'Mở ra cơ hội mới', colors: ['#4338CA', '#6366F1'],
  },
  {
    word: 'sustainable', slug: 'sustainable', partOfSpeech: 'adjective',
    ipa: {US: '/səˈsteɪnəbəl/', UK: '/səˈsteɪnəbəl/'},
    meaning: 'bền vững, có thể duy trì lâu dài',
    example: 'We need sustainable solutions for our cities.',
    translation: 'Chúng ta cần các giải pháp bền vững cho đô thị.',
    emoji: '🌍', visualLabel: 'Vì một tương lai xanh', colors: ['#0F766E', '#14B8A6'],
  },
];
