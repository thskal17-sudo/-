/** 실행: script.google.com > 새 프로젝트 > 전체 붙여넣기 > 실행. 실행할 때마다 폼이 새로 만들어집니다. */
function createAfterschoolForm() {
  var form = FormApp.create('2027 방과후 강사 지원서 (AI·코딩·컴퓨터·드론)');
  form.setTitle('[한국엑스퍼트교육원/강사잇다] 2027 방과후 강사 지원서 (AI·코딩·컴퓨터·드론)');
  form.setDescription([
    '한국엑스퍼트교육원 · 강사잇다(https://www.gangsaitda.com)',
    '',
    '2027학년도 부산·경남 방과후 강사님을 상시 모집합니다.',
    '방과후 위탁 입찰 제안용 강사 풀 사전 모집이며, 기관·입찰 최종 선정 시 계약이 확정됩니다.',
    '',
    '■ 강사료: 교육청 기준 인건비 약 80% 투명 정산 (세전, 3.3% 별도 공제, 재료비 커미션 없음)',
    '■ 서류 제출: 이력서·자격증·수료증은 PDF 또는 사진으로 이메일(thskal17@gmail.com, 제목: [강사지원] 이름_분야)로 보내 주세요.',
    '',
    '개인정보는 출강 매칭 및 학교·기관 제안서 제출 용도로만 사용합니다.'
  ].join('\n'));
  form.setConfirmationMessage('지원해 주셔서 감사합니다. 내용을 확인한 뒤 연락드리겠습니다.');

  function text(title, help, required) {
    var item = form.addTextItem().setTitle(title).setRequired(required);
    if (help) item.setHelpText(help);
    return item;
  }
  function para(title, help, required) {
    var item = form.addParagraphTextItem().setTitle(title).setRequired(required);
    if (help) item.setHelpText(help);
  }
  function checks(title, choices, other) {
    var item = form.addCheckboxItem().setTitle(title).setChoiceValues(choices).setRequired(true);
    if (other) item.showOtherOption(true);
  }
  function radio(title, choices, help) {
    var item = form.addMultipleChoiceItem().setTitle(title).setChoiceValues(choices).setRequired(true);
    if (help) item.setHelpText(help);
  }

  text('성함', '', true);
  text('연락처 (휴대폰 번호)', '예: 010-0000-0000', true);
  text('이메일', '', true).setValidation(
    FormApp.createTextValidation().setHelpText('이메일 주소를 확인해 주세요.').requireTextIsEmail().build());
  checks('지원 분야 (복수 선택 가능)', ['AI', '코딩', '컴퓨터', '드론'], false);
  text('세부 과목·프로그램', '예: 엔트리, 파이썬, 컴퓨터 자격증, 드론 조종', true);
  checks('출강 가능 지역', ['부산 북구·사상·강서', '부산 동래·연제·금정·부산진', '부산 해운대·수영·남구',
    '부산 서구·중구·동구·영도', '부산 사하구', '부산 기장군', '김해', '양산·창원', '기타 경남'], false);
  checks('출강 가능 요일', ['월', '화', '수', '목', '금', '토', '협의 가능'], false);
  checks('가능 시간대', ['오전(09~12시)', '오후(12~16시)', '방과후(14~18시)', '저녁(18시 이후)', '협의 가능'], false);
  para('관련 경력 및 학력 요약', '예: 출강 기관·기간·과목', true);
  para('보유 자격증·수료증', '', false);
  radio('서류 제출 방법', ['이메일로 PDF/사진 제출 예정', '추후 제출']);
  radio('성범죄·아동학대 전력 없음 및 배치 전 조회 동의', ['네, 결격사유가 없으며 조회에 동의합니다']);
  radio('개인정보 수집·이용 동의', ['동의합니다'],
    '· 수집 항목: 성함, 연락처, 이메일, 지원 분야·과목, 출강 조건, 경력·학력, 자격증\n· 목적: 출강 매칭 및 연락\n· 동의를 거부할 수 있으며, 거부하면 지원이 어렵습니다.');
  radio('학교·기관 제안서 제출을 위한 개인정보 제공 동의', ['동의합니다', '동의하지 않습니다'], [
    '· 받는 곳: 선택한 지역의 초·중·고등학교, 교육청, 평생학습관 등 한국엑스퍼트교육원이 제안서를 내는 교육·공공기관',
    '· 제공 목적: 교육 프로그램 제안, 방과후 위탁 입찰, 강사 심사',
    '· 제공 항목: 성함, 지원 분야·과목, 경력·학력, 자격증·수료증',
    '· 보관 기간: 심사와 계약 업무가 끝날 때까지(관련 법령에 보관 기간이 있으면 그 기간)',
    '· 제안서를 내기 전에 기관 이름을 먼저 알려 드립니다.',
    '· 동의를 거부할 수 있으며, 거부하면 제안을 통한 출강이 제한됩니다.'
  ].join('\n'));
  para('추가 메모·포트폴리오 링크', '', false);

  if (form.supportsAdvancedResponderPermissions()) form.setPublished(true);
  Logger.log('지원자용 링크(스레드에 올릴 주소): ' + form.getPublishedUrl());
  Logger.log('편집용 링크(공유 금지): ' + form.getEditUrl());
}
