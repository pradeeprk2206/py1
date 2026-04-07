import g4f

try:
    response = g4f.ChatCompletion.create(
        model=g4f.models.gpt_4o,
        messages=[{"role": "user", "content": "Say 'It works'"}],
    )
    print("SUCCESS_G4F:", response)
except Exception as e:
    print("ERROR_G4F:", str(e))
