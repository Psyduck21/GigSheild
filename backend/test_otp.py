import requests

URI = "http://127.0.0.1:8000"

print("--- REGISTERING ---")
reg = requests.post(f"{URI}/register", json={
    "phone": "9999999999",
    "password": "testpassword",
    "name": "Test User",
    "partner_id": "ZMT999",
    "platform": "zomato",
    "city": "mumbai",
    "pincode": "400017",
    "dual_platform": False,
    "tier": "shield",
    "upi_id": "test@upi"
})
print("Register Status:", reg.status_code)
print("Register Body:", reg.text)

if reg.status_code == 200:
    print("\n--- VERIFYING OTP ---")
    otp = requests.post(f"{URI}/verify-otp", json={
        "phone": "9999999999",
        "otp": "123456"
    })
    print("Verify OTP Status:", otp.status_code)
    print("Verify OTP Body:", otp.text)

