/**
 * 활천중학교 직업체험 만족도 조사 - 구글 설문지 자동 생성 스크립트
 * 사용법: script.google.com → 새 프로젝트 → 이 코드 전체 붙여넣기 → 저장 → [실행] (createSurvey)
 * 처음 실행할 때 구글 계정 권한 허용 창이 뜹니다. 실행 후 [실행 로그]에 설문 링크가 나옵니다.
 *
 * 이미 만든 설문의 '내가 참여한 직업'만 드롭다운으로 바꾸려면:
 *   위쪽 함수 선택 칸에서 updateJobToDropdown 을 고르고 [실행] (설문 링크 · QR은 그대로 유지)
 */
const JOBS = ['크리에이터', '웹툰', '간호사', '바리스타', '청년사업가'];
const JOB_TITLE = '참여한 직업체험 분야';
const JOB_HELP = '오늘 내가 체험한 직업을 골라 주세요.';

function updateJobToDropdown() {
  const files = DriveApp.getFilesByName('활천중학교 직업체험 만족도 조사');
  let latest = null;
  while (files.hasNext()) {
    const f = files.next();
    if (f.getMimeType() === MimeType.GOOGLE_FORMS && (!latest || f.getDateCreated() > latest.getDateCreated())) latest = f;
  }
  if (!latest) throw new Error('드라이브에서 "활천중학교 직업체험 만족도 조사" 설문을 찾지 못했습니다.');
  const form = FormApp.openById(latest.getId());
  const old = form.getItems().filter(function (it) { return it.getTitle() === '내가 참여한 직업' || it.getTitle() === JOB_TITLE; })[0];
  if (!old) throw new Error('"내가 참여한 직업" 문항을 찾지 못했습니다.');
  let list;
  if (old.getType() === FormApp.ItemType.LIST) {
    list = old.asListItem().setTitle(JOB_TITLE).setHelpText(JOB_HELP).setChoiceValues(JOBS).setRequired(true);
  } else {
    list = form.addListItem().setTitle(JOB_TITLE).setHelpText(JOB_HELP).setChoiceValues(JOBS).setRequired(true);
    form.deleteItem(old);
  }
  form.moveItem(list.getIndex(), 0); // 맨 첫 문항으로
  Logger.log('첫 문항 "' + JOB_TITLE + '" 드롭다운으로 바꿨습니다: ' + JOBS.join(', '));
  Logger.log('학생용 설문 링크 (변경 없음): ' + form.getPublishedUrl());
}

function createSurvey() {
  const form = FormApp.create('활천중학교 직업체험 만족도 조사');
  form.setDescription(
    '2026. 12. 10.(목) 6~7교시 직업체험 프로그램\n' +
    '여러분의 솔직한 생각은 다음 체험 프로그램을 더 좋게 만드는 데 쓰입니다. 이름은 쓰지 않아요.\n' +
    '— 한국엑스퍼트교육원'
  );
  form.setCollectEmail(false);
  form.setAllowResponseEdits(false);
  form.setProgressBar(true);
  form.setConfirmationMessage('설문에 참여해 주셔서 감사합니다!');

  // 기본 정보 (직업체험 분야를 맨 먼저)
  form.addListItem().setTitle(JOB_TITLE).setHelpText(JOB_HELP).setChoiceValues(JOBS).setRequired(true);
  form.addMultipleChoiceItem().setTitle('학년').setChoiceValues(['1학년', '2학년', '3학년']).setRequired(true);
  form.addTextItem().setTitle('반 (숫자만)')
    .setValidation(FormApp.createTextValidation().requireWholeNumber().setHelpText('숫자만 적어 주세요').build())
    .setRequired(true);

  // 1~8 만족도 (5점 척도)
  const scale = ['매우 그렇다', '그렇다', '보통', '아니다', '전혀 아니다'];
  const questions = [
    '오늘 직업체험 프로그램에 전반적으로 만족한다.',
    '체험 내용이 재미있었다.',
    '강사님의 설명이 이해하기 쉬웠다.',
    '직접 해 보는 체험 활동이 충분했다.',
    '체험 시간(6~7교시)이 적당했다.',
    '이 직업이 어떤 일을 하는지 알게 되었다.',
    '나의 진로를 생각해 보는 데 도움이 되었다.',
    '다음에도 이런 직업체험에 참여하고 싶다.'
  ];
  form.addSectionHeaderItem().setTitle('만족도 문항').setHelpText('해당하는 곳에 하나만 체크해 주세요.');
  questions.forEach(function (q, i) {
    form.addMultipleChoiceItem().setTitle((i + 1) + '. ' + q).setChoiceValues(scale).setRequired(true);
  });

  // 9 도움이 된 것 (복수 선택)
  form.addCheckboxItem().setTitle('9. 수업 중 어떤 것이 도움이 되었나요?')
    .setHelpText('해당하는 것을 모두 체크해 주세요.')
    .setChoiceValues(['강사님의 직업 이야기', '직접 해 보는 체험', '내가 만든 결과물', '모둠 · 친구와 협력',
                      '질문하고 답하는 시간', '직업에 필요한 능력', '진로 · 진학 정보'])
    .showOtherOption(true)
    .setRequired(true);

  // 10 서술형
  form.addParagraphTextItem().setTitle('10-1. 오늘 체험에서 가장 좋았던 점은?');
  form.addParagraphTextItem().setTitle('10-2. 아쉬웠던 점이나 바라는 점은?');

  // 응답을 모을 구글 시트 연결
  const sheet = SpreadsheetApp.create('활천중 직업체험 만족도 조사 (응답)');
  form.setDestination(FormApp.DestinationType.SPREADSHEET, sheet.getId());

  Logger.log('학생용 설문 링크: ' + form.getPublishedUrl());
  Logger.log('설문 수정 링크: ' + form.getEditUrl());
  Logger.log('응답 시트 링크: ' + sheet.getUrl());
}
