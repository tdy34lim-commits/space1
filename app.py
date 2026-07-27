import streamlit as st

def mysum(x, y):
    return x + y

st.title('두 숫자 합 계산기')

st.write('두 개의 숫자를 입력하여 합을 계산합니다.')

num1 = st.number_input('첫 번째 숫자를 입력하세요:', value=0)
num2 = st.number_input('두 번째 숫자를 입력하세요:', value=0)

if st.button('합 계산'):
    result = mysum(num1, num2)
    st.write(f'두 숫자의 합은: {result}')

