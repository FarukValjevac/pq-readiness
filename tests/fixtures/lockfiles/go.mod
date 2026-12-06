module example.com/app

go 1.23.4

require (
	github.com/golang-jwt/jwt/v5 v5.2.1
	golang.org/x/crypto v0.31.0 // indirect
)

require github.com/cloudflare/circl v1.5.0

replace example.com/old => ./old
