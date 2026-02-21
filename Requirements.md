# 이번 요구사항 

아래 프로젝트 요구사항에서 두가지를 갱신했음. 반영해줘

### task1
- 이동 정리는 copy 가 아니라 move 이다. 원래 디렉토리에는 파일을 남기지 않고 move operation 으로 처리한다.

### task2 
contents_YYMMDD_read.json 를 openai completion api 에 입력으로 준 후 아래 내용들을 질의한 후 query_output_YYMMDD.json 으로 출력한다.
- 한글 파일명 제안
- 영문 파일명 제안
- 주요 키워드
- 텍스트 완성도 (draft=작성중 혹은 작성하다가 만 느낌, memo=짤막한 메모 수준 정리, sane=잘 정돈됨 혹은 그밖의 표현)
- 카테고리 제안
이 때 전체를 그대로 저장하지 말고, raw_response 안의 json 내용을 json 파일로 저장한다.

질의 옵션과 프롬프트는 query_prompt.json 에 기본적인 것을 세팅해두고, 해당 파일을 사용한다.



--------
# 프로젝트 요구사항

windows 의 notepad++ 의 저장되지 않은 백업 파일 찾아서 정리해주는 개인 도구

### 폴더 및 파일구성 예시

notepad++ 의 저장되지 않은 백업은 아래와 같은 식으로 있어
```
C:\Users\cksong\AppData\Roaming\Notepad++\backup>dir /b
Requirements.md@2026-02-21_142136
새로운 100@2026-02-06_155520
새로운 101@2026-02-06_190258
새로운 102@2026-02-10_115013
새로운 103@2026-02-10_122503
새로운 104@2026-02-10_144710
새로운 105@2026-02-10_163140
새로운 106@2026-02-11_144042
새로운 107@2026-02-11_155337
새로운 108@2026-02-12_114717
새로운 109@2026-02-12_170607
새로운 10@2025-10-15_192244
새로운 110@2026-02-13_152605
새로운 111@2026-02-13_155619
새로운 112@2026-02-13_162942
```

### 설정파일 및 환경변수 세팅

NewFilePrefixes=New,새로운 # 새 파일에 대한 기본 파일명 prefix
OpenAiSecret=
MaxSizeToRead=8192


## 프로그램의 기본동작

argument 로 아래 각 task 실행 가능하고 all 사용시 모든 태스크 순차적으로 진행할 수 있는 커맨드라인 프로그램


### task1


- 파일들을 순회하면서 NewFilePrefixes 로 시작하는 파일들을 새 output 폴더로 정리

정리할때 파일명은 기존 timestamp 를 파싱해서 YYMMDD_파일명으로 설정. 가령,
Requirements.md@2026-02-21_142136
새로운 100@2026-02-06_155520
는 각각
260221_Requirements.md
260226_새로운 100
이 된다.

- MaxSizeToRead 초과 사이즈 파일들은 현재디렉토리 아래 out_YYMMDD_large 형식 디렉토리로 이동 정리(오늘날짜).
- MaxSizeToRead 이하 사이즈 파일들은,현재디렉토리 아래 out_YYMMDD_read 형식 디렉토리로 폴더를 만들어서 이동 정리 (현재날짜) 아래와 같이 정리하되, openapi 호출이 가능하도록 하나의 json 에 정리파일명과 본문 내용을 쌓아나간다.
- 모든 파일 처리 후 query_input_YYMMDD_read.json 에 쌓은 json 저장.
- 이동 정리는 copy 가 아니라 move 이다. 원래 디렉토리에는 파일을 남기지 않고 move operation 으로 처리한다.


### task2 

contents_YYMMDD_read.json 를 openai completion api 에 입력으로 준 후 아래 내용들을 질의한 후 query_output_YYMMDD.json 으로 출력한다.
- 한글 파일명 제안
- 영문 파일명 제안
- 주요 키워드
- 텍스트 완성도 (draft=작성중 혹은 작성하다가 만 느낌, memo=짤막한 메모 수준 정리, sane=잘 정돈됨 혹은 그밖의 표현)
- 카테고리 제안
이 때 전체를 그대로 저장하지 말고, raw_response 안의 json 내용을 json 파일로 저장한다.

질의 옵션과 프롬프트는 query_prompt.json 에 기본적인 것을 세팅해두고, 해당 파일을 사용한다.

