from urllib.parse import urlparse

parts = urlparse("https://github.com/Anisha7777777/Envix")

print(parts.scheme)
print(parts.hostname)
print(parts.path)

part = parts.path.strip('/').split('/')
print(part)
print(part[0])
print(part[1])