from openai import OpenAI
from main_utils.singleton import SingletonMeta


class ChatGPT(metaclass=SingletonMeta):
    client = OpenAI()

    def run(self, msg):

        completion = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a nursing department's professor, help the user to generate a nursing scenario."},
                {"role": "user", "content": f"간호학과 학생들이 {msg} 환자를 돌보는 시뮬레이션 시나리오를 생성해줘. 시나리오의 목표를 5개 작성해주고, 환자 프로필에 키, 체중, 직업, 보호자, 가족력, 알레르기, 예방접종, 흡연, 음주, 종교, 과거력, 복용약물 등의 내용을 포함하고 현재 환자의 상태를 포함하여 생성해주고 상황해설을 포함해서 작성해줘. 이 상황을 기반으로 환자와 간호사의  0분 길이의 대화시나리오를 작성해줘"}
            ]
        )
        return completion.choices[0].message
