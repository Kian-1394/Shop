from kavenegar import *


def send_otp_code(phone_number, code):
    try:
        api = KavenegarAPI("6D526C384C375A68484751614E30425555795A475444666F5972584F436E487063302B7A716D4A733747553D")
        params = {
            "sender": "",
            "receptor": phone_number,
            "message": f" کد تایید شما {code}",
        }

        response = api.sms_send(params)
        print(response)

    except APIException as e:
        print(e)
    except HTTPException as e:
        print(e)
