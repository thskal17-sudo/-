/**
 * 중소기업 이해 · AI 자기소개서 교육 학생 만족도 조사 - 구글 설문지 자동 생성 스크립트
 *
 * 사용법
 *  1) script.google.com → [새 프로젝트] → 이 코드 전체를 붙여넣기 → 저장
 *  2) 아래 SCHOOL(학교명)과 EDU_DATE(교육 날짜)를 채우기 (비워 두어도 만들어집니다)
 *  3) 위쪽 함수 선택 칸에서 createSurvey 를 고르고 [실행]
 *  4) 처음 실행할 때 구글 계정 권한 허용 창이 뜹니다 → 허용
 *  5) 아래 [실행 로그]에 학생용 설문 링크 · 수정 링크 · 응답 시트 링크가 나옵니다
 */
const SCHOOL = '동의고등학교';
const EDU_DATE = '2026. 12. 16.(수)';
const GRADE = '2학년';

function createSurvey() {
  const title = (SCHOOL ? SCHOOL + ' ' : '') + '중소기업 이해 · AI 자기소개서 교육 만족도 조사';
  const form = FormApp.create(title);
  form.setDescription(
    (EDU_DATE ? EDU_DATE + ' ' : '') + GRADE + ' 대상 교육\n' +
    '오늘 교육에 대한 여러분의 솔직한 생각을 들려주세요.\n' +
    '응답은 다음 교육을 더 좋게 만드는 데만 쓰이며, 이름은 쓰지 않습니다.\n' +
    '— 한국엑스퍼트교육원'
  );
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setProgressBar(true);
  form.setConfirmationMessage('설문에 참여해 주셔서 감사합니다!');

  // 기본 정보 (2학년 대상이라 학년 문항은 없음)
  form.addMultipleChoiceItem().setTitle('학과').setChoiceValues(['전기과', '토목과', '기계과']).setRequired(true);
  form.addTextItem().setTitle('반 (숫자만)')
    .setValidation(FormApp.createTextValidation().requireWholeNumber().setHelpText('숫자만 적어 주세요').build())
    .setRequired(true);

  // 1~8 만족도 (5점 척도)
  const scale = ['매우 그렇다', '그렇다', '보통', '아니다', '전혀 아니다'];
  const sections = [
    ['교육 전반', [
      '오늘 교육에 전반적으로 만족한다.',
      '강사님의 설명이 이해하기 쉬웠다.'
    ]],
    ['중소기업 이해', [
      '중소기업이 어떤 곳이고 어떤 일을 하는지 알게 되었다.',
      '부산에 있는 중소기업에 대한 인식이 좋아졌다.',
      '부산의 중소기업을 나의 진로(취업) 선택지로 생각해 보게 되었다.'
    ]],
    ['AI 활용 자기소개서', [
      'AI 프롬프트를 활용하니 자기소개서를 작성하기가 쉬웠다.',
      '앞으로도 AI를 활용해 자기소개서를 스스로 고쳐 쓸 수 있을 것 같다.',
      'AI가 써 준 글을 그대로 쓰지 않고, 나의 경험에 맞게 고쳐 써야 한다는 것을 알게 되었다.'
    ]]
  ];
  let n = 0;
  sections.forEach(function (sec) {
    form.addSectionHeaderItem().setTitle(sec[0]).setHelpText('해당하는 곳에 하나만 체크해 주세요.');
    sec[1].forEach(function (q) {
      n += 1;
      form.addMultipleChoiceItem().setTitle(n + '. ' + q).setChoiceValues(scale).setRequired(true);
    });
  });

  // 9 도움이 된 활동 (복수 선택)
  form.addSectionHeaderItem().setTitle('도움이 된 점과 의견');
  form.addCheckboxItem().setTitle('9. 오늘 교육에서 어떤 활동이 도움이 되었나요?')
    .setHelpText('해당하는 것을 모두 체크해 주세요.')
    .setChoiceValues(['중소기업이 하는 일 알아보기', '부산 지역 중소기업 사례', 'AI 프롬프트 사용법 배우기',
                      'AI로 자기소개서 초안 써 보기', '강사님의 피드백', '친구 · 모둠과 함께한 활동'])
    .showOtherOption(true)
    .setRequired(true);

  // 10 서술형
  form.addParagraphTextItem().setTitle('10-1. 오늘 교육에서 가장 좋았던 점은?');
  form.addParagraphTextItem().setTitle('10-2. 아쉬웠던 점이나 더 배우고 싶은 점은?');

  // 응답을 모을 구글 시트 연결
  const sheet = SpreadsheetApp.create(title + ' (응답)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  Logger.log('학생용 설문 링크: ' + form.getPublishedUrl());
  Logger.log('설문 수정 링크: ' + form.getEditUrl());
  Logger.log('응답 시트 링크: ' + sheet.getUrl());
}
