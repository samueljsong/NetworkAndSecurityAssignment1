import crypt

password = "c"
salt = "$6$salt123$"   # SHA-512
print(crypt.crypt(password, salt))