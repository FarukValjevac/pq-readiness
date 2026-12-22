"""Every built-in rule: one line it must match and one it must not."""

from pathlib import Path

import pytest

from pq_readiness.rules import load_rules

RULES = {r.id: r for r in load_rules()}

CASES: list[tuple[str, str, str, str]] = [
    # (rule id, file name, matching line, non-matching line)
    ("rsa-keygen", "Keys.scala", 'KeyPairGenerator.getInstance("RSA")', 'KeyPairGenerator.getInstance("ML-DSA")'),
    ("rsa-keygen", "Keys.groovy", 'KeyPairGenerator.getInstance("RSA")', 'KeyPairGenerator.getInstance("ML-DSA")'),
    ("ecdsa-keygen", "Keys.scala", 'KeyPairGenerator.getInstance("EC")', 'KeyPairGenerator.getInstance("ML-DSA")'),
    ("ecdsa-keygen", "Keys.groovy", 'KeyPairGenerator.getInstance("EC")', 'KeyPairGenerator.getInstance("ML-DSA")'),
    ("ecdh-dh-key-exchange", "Kex.scala", 'KeyAgreement.getInstance("ECDH")', 'KeyAgreement.getInstance("ML-KEM")'),
    ("ecdh-dh-key-exchange", "Kex.groovy", 'KeyAgreement.getInstance("ECDH")', 'KeyAgreement.getInstance("ML-KEM")'),
    ("jwt-rsa", "Auth.scala", "SignatureAlgorithm.RS256", "Algorithm::HS256"),
    ("jwt-rsa", "Auth.groovy", "SignatureAlgorithm.RS256", "Algorithm::HS256"),
    ("jwt-ecdsa", "Auth.scala", "SignatureAlgorithm.ES256", "Algorithm::HS256"),
    ("jwt-ecdsa", "Auth.groovy", "SignatureAlgorithm.ES256", "Algorithm::HS256"),
    ("tls-legacy-protocol", "Tls.scala", 'SSLContext.getInstance("TLSv1.2")', 'SSLContext.getInstance("TLSv1.3")'),
    ("tls-legacy-protocol", "Tls.groovy", 'SSLContext.getInstance("TLSv1.2")', 'SSLContext.getInstance("TLSv1.3")'),
    (
        "token-long-lifetime",
        "Token.scala",
        "token.expiresAt = now.plus(Duration.ofDays(30))",
        "token.expiresAt = now.plus(Duration.ofMinutes(15))",
    ),
    (
        "token-long-lifetime",
        "Token.groovy",
        "token.expiresAt = now.plus(Duration.ofDays(30))",
        "token.expiresAt = now.plus(Duration.ofMinutes(15))",
    ),
    ("jwt-rsa", "auth.py", 'jwt.encode(p, key, algorithm="RS256")', 'algorithm="HS256"'),
    ("jwt-rsa", "Auth.java", "SignatureAlgorithm.RS256", "Algorithm::HS256"),
    ("jwt-rsa", "Auth.kt", "SignatureAlgorithm.RS256", "Algorithm::HS256"),
    ("jwt-rsa", "auth.rs", "Algorithm::RS256", "Algorithm::HS256"),
    ("jwt-rsa", "auth.rs", "Algorithm::PS256", "Algorithm::EdDSA"),
    ("rsa-keygen", "keys.py", "rsa.generate_private_key(public_exponent=65537, key_size=2048)", "aes.encrypt(x)"),
    ("rsa-keygen", "Keys.java", 'KeyPairGenerator.getInstance("RSA")', 'KeyPairGenerator.getInstance("ML-DSA")'),
    (
        "rsa-keygen",
        "keys.rs",
        "let key = RsaPrivateKey::new(&mut rng, 2048)?;",
        "let key = RsaPrivateKey::from_pkcs8_pem(&pem)?;",
    ),
    ("rsa-keygen", "keys.rs", "let rsa = Rsa::generate(2048)?;", "let rsa = Rsa::public_key_from_pem(&pem)?;"),
    ("ecdsa-keygen", "keys.rs", "let ec = EcKey::generate(&group)?;", "let ec = EcKey::private_key_from_pem(&pem)?;"),
    (
        "ecdsa-keygen",
        "keys.rs",
        "let pkcs8 = EcdsaKeyPair::generate_pkcs8(&ECDSA_P256_SHA256_FIXED_SIGNING, &rng)?;",
        "let pair = EcdsaKeyPair::from_pkcs8(&ECDSA_P256_SHA256_FIXED_SIGNING, &pkcs8)?;",
    ),
    ("ecdsa-keygen", "sign.ts", "generateKeyPairSync('ec', { namedCurve: 'P-256' })", "generateKeyPairSync('ed448')"),
    ("rsa-keygen", "keys.rb", "key = OpenSSL::PKey::RSA.new(2048)", "key = OpenSSL::PKey.read(pem)"),
    ("rsa-keygen", "keys.rb", "key = OpenSSL::PKey::RSA.generate(2048)", "digest = OpenSSL::Digest::SHA256.new"),
    (
        "ecdsa-keygen",
        "keys.rb",
        'ec = OpenSSL::PKey::EC.generate("prime256v1")',
        'ed = OpenSSL::PKey.generate_key("ED25519")',
    ),
    (
        "rsa-keygen",
        "keys.php",
        '$key = openssl_pkey_new(["private_key_type" => OPENSSL_KEYTYPE_RSA, "private_key_bits" => 2048]);',
        '$hash = hash("sha256", $data);',
    ),
    ("rsa-keygen", "keys.php", "$private = RSA::createKey(2048);", "$private = PublicKeyLoader::load($pem);"),
    (
        "ecdsa-keygen",
        "keys.php",
        '$ec = openssl_pkey_new(["private_key_type" => OPENSSL_KEYTYPE_EC, "curve_name" => "prime256v1"]);',
        '$cfg = ["digest_alg" => "sha256"];',
    ),
    ("ecdsa-keygen", "keys.php", "$private = EC::createKey('secp256r1');", "$private = EC::loadPrivateKey($pem);"),
    ("rsa-keygen", "keys.c", "RSA_generate_key_ex(rsa, 2048, e, NULL);", "RSA_free(rsa);"),
    ("rsa-keygen", "keys.h", "RSA_generate_key(2048, e, NULL, NULL);", "my_RSA_generate_key(2048, e, NULL, NULL);"),
    ("rsa-keygen", "keys.h", "EVP_RSA_gen(2048);", "EVP_RSA_gen_custom(2048);"),
    (
        "rsa-keygen",
        "keys.cc",
        "EVP_PKEY_CTX_new_id(EVP_PKEY_RSA, NULL);",
        "EVP_PKEY_CTX_new_id(EVP_PKEY_ML_DSA_65, NULL);",
    ),
    (
        "rsa-keygen",
        "keys.cpp",
        'EVP_PKEY_CTX_new_from_name(nullptr, "RSA", nullptr);',
        'EVP_PKEY_CTX_new_from_name(nullptr, "RSA-PSS", nullptr);',
    ),
    ("ecdsa-keygen", "keys.hpp", "EC_KEY_generate_key(eckey);", "EC_KEY_free(eckey);"),
    ("ecdsa-keygen", "keys.c", 'EVP_EC_gen("prime256v1");', 'EVP_EC_gen_custom("prime256v1");'),
    (
        "ecdsa-keygen",
        "keys.cpp",
        "EVP_PKEY_CTX_new_id ( EVP_PKEY_EC, nullptr);",
        "EVP_PKEY_CTX_new_id(EVP_PKEY_ECX, nullptr);",
    ),
    (
        "ecdh-dh-key-exchange",
        "kex.rs",
        "let secret = EphemeralSecret::random_from_rng(OsRng);",
        "let secret = MlKem768::generate(&mut rng);",
    ),
    (
        "ecdh-dh-key-exchange",
        "kex.rs",
        "let secret = p256::ecdh::EphemeralSecret::random(&mut OsRng);",
        "let secret = CustomEphemeralSecret::random(&mut OsRng);",
    ),
    (
        "ecdh-dh-key-exchange",
        "kex.rs",
        "let secret = agreement::EphemeralPrivateKey::generate(&agreement::X25519, &rng)?;",
        "let secret = agreement::EphemeralPrivateKey::generate_custom(&rng)?;",
    ),
    ("ecdh-dh-key-exchange", "kex.rb", "dh = OpenSSL::PKey::DH.new(2048)", "OpenSSL::PKey::DSA.new(2048)"),
    (
        "ecdh-dh-key-exchange",
        "kex.php",
        "openssl_pkey_new(['private_key_type' => OPENSSL_KEYTYPE_DH]);",
        "openssl_pkey_new(['private_key_type' => OPENSSL_KEYTYPE_DSA]);",
    ),
    (
        "ecdh-dh-key-exchange",
        "kex.php",
        "openssl_dh_compute_key($peer, $key);",
        "custom_openssl_dh_compute_key($peer, $key);",
    ),
    ("ecdh-dh-key-exchange", "kex.php", "openssl_pkey_derive($peer, $key);", "openssl_pkey_export($key, $output);"),
    ("ecdh-dh-key-exchange", "kex.js", "const ecdh = crypto.createECDH('prime256v1')", "crypto.createHash('sha256')"),
    ("ecdh-dh-key-exchange", "Kex.cs", "using var ecdh = ECDiffieHellman.Create();", "MLKem.GenerateKey()"),
    (
        "rsa-keygen",
        "Keys.swift",
        "let attributes = [kSecAttrKeyType as String: kSecAttrKeyTypeRSA]",
        "let other = kSecAttrKeyTypeRSACustom",
    ),
    (
        "ecdsa-keygen",
        "Keys.swift",
        "let attributes = [kSecAttrKeyType as String: kSecAttrKeyTypeECSECPrimeRandom]",
        "let other = kSecAttrKeyTypeECSECPrimeRandomCustom",
    ),
    ("ecdsa-keygen", "Keys.swift", "let key = P256.Signing.PrivateKey()", "let key = MLDSA65.PrivateKey()"),
    ("ecdsa-keygen", "Keys.swift", "let key = P384.Signing.PrivateKey()", "let key = Curve25519.Signing.PrivateKey()"),
    ("ecdsa-keygen", "Keys.swift", "let key = P521.Signing.PrivateKey()", "let key = MyP521.Signing.PrivateKey()"),
    (
        "ecdh-dh-key-exchange",
        "Keys.swift",
        "let key = P256.KeyAgreement.PrivateKey()",
        "let key = MLKEM768.PrivateKey()",
    ),
    (
        "ecdh-dh-key-exchange",
        "Keys.swift",
        "let key = P384.KeyAgreement.PrivateKey()",
        "let key = Curve25519.Signing.PrivateKey()",
    ),
    (
        "ecdh-dh-key-exchange",
        "Keys.swift",
        "let key = P521.KeyAgreement.PrivateKey()",
        "let hash = SHA256.hash(data: d)",
    ),
    (
        "ecdh-dh-key-exchange",
        "Keys.swift",
        "let key = Curve25519.KeyAgreement.PrivateKey()",
        "let key = MyCurve25519.KeyAgreement.PrivateKey()",
    ),
    (
        "tls-classical-groups",
        "nginx.conf",
        "ssl_ecdh_curve X25519:prime256v1;",
        "ssl_ecdh_curve X25519MLKEM768:X25519;",
    ),
    ("tls-legacy-protocol", "nginx.conf", "ssl_protocols TLSv1.2 TLSv1.3;", "ssl_protocols TLSv1.3;"),
    (
        "tls-legacy-protocol",
        "tls.rs",
        "builder.set_min_proto_version(Some(SslVersion::TLS1))?;",
        "builder.set_min_proto_version(Some(SslVersion::TLS1_3))?;",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        "builder.set_min_proto_version(Some(SslVersion::TLS1_1))?;",
        "builder.set_min_proto_version(Some(SslVersion::TLS1_3))?;",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        "builder.set_min_proto_version(Some(SslVersion::TLS1_2))?;",
        "builder.set_min_proto_version(Some(SslVersion::TLS1_3))?;",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        ".min_protocol_version(Some(Protocol::Tlsv10))",
        ".min_protocol_version(Some(Protocol::Tlsv13))",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        ".min_protocol_version(Some(Protocol::Tlsv11))",
        ".min_protocol_version(Some(Protocol::Tlsv13))",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        ".min_protocol_version(Some(Protocol::Tlsv12))",
        ".min_protocol_version(Some(Protocol::Tlsv13))",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        ".with_protocol_versions(&[&rustls::version::TLS12])",
        ".with_protocol_versions(&[&rustls::version::TLS13])",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        "rustls::version::TLS12",
        "rustls::version::TLS12_DISABLED",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        "SslVersion::TLS1_2",
        "SslVersion::TLS1_2_DISABLED",
    ),
    (
        "tls-legacy-protocol",
        "tls.rs",
        "Protocol::Tlsv12",
        "Protocol::Tlsv12_DISABLED",
    ),
    (
        "tls-legacy-protocol",
        "httpd.conf",
        "SSLProtocol all -SSLv3",
        "SSLProtocol all -SSLv3 -TLSv1 -TLSv1.1 -TLSv1.2",
    ),
    (
        "tls-legacy-protocol",
        "apache2-vhost",
        "sslprotocol -all +TLSv1.3 +TLSv1.2",
        "SSLProtocol -all +TLSv1.3",
    ),
    (
        "tls-legacy-protocol",
        "httpd.conf",
        "SSLProtocol all -TLSv1 -TLSv1.1 -TLSv1.2 +TLSv1.1",
        "SSLProtocol all TLSv1.3",
    ),
    (
        "tls-legacy-protocol",
        "httpd.conf",
        "SSLProtocol TLSv1.3 +TLSv1",
        "SSLProtocol all -all +TLSv1.3",
    ),
    (
        "tls-legacy-protocol",
        "haproxy.cfg",
        "ssl-default-bind-options ssl-min-ver TLSv1.2",
        "ssl-default-bind-options ssl-min-ver TLSv1.3",
    ),
    (
        "tls-legacy-protocol",
        "frontend.cfg",
        "bind :443 ssl ssl-min-ver TLSv1.0",
        "bind :443 ssl ssl-min-ver TLSv1.3 # ssl-min-ver TLSv1.0",
    ),
    (
        "tls-classical-groups",
        "apache2.conf",
        'SSLOpenSSLConfCmd Groups "X25519:prime256v1"',
        'SSLOpenSSLConfCmd Groups "X25519MLKEM768:X25519"',
    ),
    (
        "tls-classical-groups",
        "httpd-vhost",
        "SSLOpenSSLConfCmd Curves P-256:X25519",
        "# SSLOpenSSLConfCmd Curves P-256:X25519",
    ),
    (
        "tls-classical-groups",
        "haproxy.cfg",
        "ssl-default-bind-curves X25519:P-256",
        "ssl-default-bind-curves X25519MLKEM768:X25519",
    ),
    (
        "tls-classical-groups",
        "haproxy-edge",
        "bind :443 ssl curves X25519:P-256 # MLKEM reminder",
        "bind :443 ssl curves x25519mlkem768:X25519",
    ),
    (
        "tls-classical-groups",
        "frontend.cfg",
        "curves X25519:P-256",
        "bind :443 ssl # curves X25519:P-256",
    ),
    (
        "tls-legacy-protocol",
        "Example.java",
        'SSLContext.getInstance("TLSv1.2")',
        'SSLContext.getInstance("TLSv1.3")',
    ),
    (
        "tls-legacy-protocol",
        "Example.kt",
        'SSLContext.getInstance("TLSv1.1")',
        'SSLContext.getInstance("TLS")',
    ),
    (
        "tls-legacy-protocol",
        "tls.rb",
        "ctx.min_version = OpenSSL::SSL::TLS1_1_VERSION",
        "ctx.min_version = OpenSSL::SSL::TLS1_3_VERSION",
    ),
    (
        "tls-legacy-protocol",
        "tls.php",
        "curl_setopt($ch, CURLOPT_SSLVERSION, CURL_SSLVERSION_TLSv1_0);",
        "curl_setopt($ch, CURLOPT_SSLVERSION, CURL_SSLVERSION_TLSv1_3);",
    ),
    (
        "tls-legacy-protocol",
        "tls.php",
        "stream_socket_enable_crypto($s, true, STREAM_CRYPTO_METHOD_TLSv1_1_CLIENT);",
        "stream_socket_enable_crypto($s, true, STREAM_CRYPTO_METHOD_TLSv1_3_CLIENT);",
    ),
    (
        "tls-legacy-protocol",
        "tls.c",
        "SSL_CTX_set_min_proto_version(ctx, TLS1_2_VERSION);",
        "SSL_CTX_set_min_proto_version(ctx, TLS1_3_VERSION);",
    ),
    (
        "tls-legacy-protocol",
        "tls.h",
        "SSL_set_min_proto_version(ssl, TLS1_VERSION);",
        "SSL_set_min_proto_version(ssl, TLS1_3_VERSION);",
    ),
    (
        "tls-legacy-protocol",
        "tls.cc",
        "ctx = SSL_CTX_new(TLSv1_2_method());",
        "ctx = SSL_CTX_new(TLS_method());",
    ),
    (
        "tls-legacy-protocol",
        "tls.cpp",
        "SSL_CTX_set_max_proto_version(ctx, TLS1_1_VERSION);",
        "SSL_CTX_set_max_proto_version(ctx, TLS1_3_VERSION);",
    ),
    (
        "tls-legacy-protocol",
        "tls.hpp",
        "SSL_set_max_proto_version (ssl, TLS1_2_VERSION);",
        "const auto version = TLS1_2_VERSION;",
    ),
    ("ssh-classical-key", "deploy_key.pub", "ssh-ed25519 AAAAC3Nza user@host", "# ssh-ed25519 notes"),
    ("ssh-classical-key", "id_ed25519", "-----BEGIN OPENSSH PRIVATE KEY-----", "-----BEGIN RSA PRIVATE KEY-----"),
    ("jwt-ecdsa", "auth.ts", "sign(p, key, { algorithm: 'ES256' })", "algorithm: 'EDDSA'"),
    ("jwt-ecdsa", "Auth.java", "SignatureAlgorithm.ES256", "Algorithm::HS256"),
    ("jwt-ecdsa", "Auth.kt", "SignatureAlgorithm.ES256", "Algorithm::HS256"),
    ("jwt-ecdsa", "auth.rs", "Algorithm::ES256", "Algorithm::HS256"),
    ("jwt-ecdsa", "auth.rs", "Algorithm::ES384", "Algorithm::EdDSA"),
    ("jwt-ecdsa", "auth.rs", "Algorithm::ES512", "Algorithm::HS256"),
    (
        "token-long-lifetime",
        "auth.js",
        "jwt.sign(p, key, { expiresIn: '30d' })",
        "jwt.sign(p, key, { expiresIn: '15m' })",
    ),
    ("token-long-lifetime", "auth.ts", 'const opts = { expiresIn: "48h" }', 'const opts = { expiresIn: "1d" }'),
    ("token-long-lifetime", "auth.js", "sign(p, k, { expiresIn: 2592000 })", "sign(p, k, { expiresIn: 3600 })"),
    (
        "token-long-lifetime",
        "auth.py",
        '"exp": datetime.now(UTC) + timedelta(days=30),',
        '"exp": datetime.now(UTC) + timedelta(minutes=15),',
    ),
    (
        "token-long-lifetime",
        "auth.py",
        "ACCESS_TOKEN_EXPIRES = timedelta(hours=48)",
        "cache_expiry = timedelta(hours=2)",
    ),
    (
        "token-long-lifetime",
        "auth.py",
        "REFRESH_TOKEN_EXPIRY = datetime.timedelta(days=30)",
        "CA_EXPIRY = datetime.timedelta(days=10 * 365)",
    ),
    (
        "token-long-lifetime",
        "auth.py",
        "session_lifetime = timedelta(days=7)",
        "CERT_EXPIRY = datetime.timedelta(days=199)",
    ),
    ("token-long-lifetime", "auth.py", "token_ttl = timedelta(weeks=2)", "CRL_EXPIRY = datetime.timedelta(days=7)"),
    (
        "token-long-lifetime",
        "Tokens.java",
        ".setExpiration(Date.from(now.plus(Duration.ofDays(30))))  // token",
        ".setExpiration(Date.from(now.plus(Duration.ofMinutes(15))))  // token",
    ),
    (
        "token-long-lifetime",
        "Tokens.cs",
        "Expires = DateTime.UtcNow.AddDays(30),",
        "Expires = DateTime.UtcNow.AddMinutes(15),",
    ),
    (
        "token-long-lifetime",
        "auth.go",
        '"exp": time.Now().Add(time.Hour * 24 * 30).Unix(),',
        '"exp": time.Now().Add(time.Minute * 15).Unix(),',
    ),
    (
        "token-long-lifetime",
        "auth.go",
        "ExpiresAt: jwt.NewNumericDate(time.Now().AddDate(0, 1, 0)),",
        "AddDate(0, 0, 1)",
    ),
    ("token-long-lifetime", ".env", "JWT_EXPIRES_IN=30d", "JWT_EXPIRES_IN=15m"),
    ("token-long-lifetime", "config.yaml", "access_token_ttl: 7d", "cache_ttl: 7d"),
    (
        "token-no-expiry",
        "auth.js",
        "const t = jwt.sign({ sub: user.id }, process.env.SECRET)",
        "jwt.sign({ sub: id }, s, opts)",
    ),
    (
        "ssh-kex-classical",
        "sshd_config",
        "KexAlgorithms curve25519-sha256,ecdh-sha2-nistp256",
        "KexAlgorithms mlkem768x25519-sha256,curve25519-sha256",
    ),
    (
        "ssh-kex-classical",
        "sshd_config",
        "KexAlgorithms -mlkem768x25519-sha256",
        "KexAlgorithms +diffie-hellman-group14-sha256",
    ),
    (
        "ssh-host-key-settings",
        "sshd_config",
        "HostKey /etc/ssh/ssh_host_ed25519_key",
        "# HostKey /etc/ssh/ssh_host_rsa_key",
    ),
    (
        "ssh-host-key-settings",
        "sshd_config",
        "PubkeyAcceptedAlgorithms ssh-ed25519,rsa-sha2-512",
        "PasswordAuthentication no",
    ),
    (
        "ssh-keygen-classical",
        "setup.sh",
        'ssh-keygen -t ed25519 -f deploy_key -N ""',
        "ssh-keygen -l -f deploy_key.pub",
    ),
    (
        "ssh-keygen-classical",
        "setup.ps1",
        "ssh-keygen -t rsa -b 4096 -f deploy",
        "ssh-keygen -l -f key.pub",
    ),
    (
        "ssh-keygen-classical",
        "tasks.rb",
        'system("ssh-keygen -t ed25519 -f key")',
        "ssh-keygen -l -f key.pub",
    ),
    (
        "ssh-keygen-classical",
        "Rakefile",
        'sh "ssh-keygen -t ecdsa -f deploy"',
        "ssh-keygen -l -f key.pub",
    ),
    (
        "ssh-keygen-classical",
        "Justfile",
        "ssh-keygen -t rsa -b 4096 -f deploy",
        "ssh-keygen -l -f key.pub",
    ),
    ("git-commit-signing", ".gitconfig", "    gpgsign = true", "    autocrlf = input"),
    (
        "git-commit-signing",
        "setup.sh",
        "git config --global user.signingkey ~/.ssh/id_ed25519.pub",
        "git config --global user.name me",
    ),
    ("git-commit-signing", ".gitconfig", "    format = ssh", "    format = short"),
    ("cosign-key", "release.yml", "run: cosign sign --key cosign.key $IMAGE", "run: cosign sign $IMAGE"),
    ("cosign-key", "Makefile", "\tcosign generate-key-pair", "\tcosign verify $(IMAGE)"),
    ("code-signing-tool", "build.ps1", "signtool sign /fd SHA256 /a app.exe", "signtool verify /pa app.exe"),
    (
        "code-signing-tool",
        "pom.xml",
        "<artifactId>maven-jarsigner-plugin</artifactId>",
        "<artifactId>maven-jar-plugin</artifactId>",
    ),
    ("code-signing-tool", "release.sh", "apksigner sign --ks release.jks app.apk", "apksigner verify app.apk"),
    ("code-signing-tool", "app.gradle", "    signingConfigs {", "    buildTypes {"),
    (
        "code-signing-tool",
        "release.zsh",
        "codesign -s DeveloperID dist/app.app",
        "codesign --verify --deep dist/app.app",
    ),
    (
        "code-signing-tool",
        "release.sh",
        "osslsigncode sign -pkcs12 signer.p12 -in app.exe -out signed.exe",
        "osslsigncode verify signed.exe",
    ),
    ("code-signing-tool", "Justfile", "rpmsign --addsign dist/*.rpm", "rpm --checksig dist/*.rpm"),
    (
        "tls-hybrid-not-first",
        "nginx.conf",
        "ssl_ecdh_curve X25519:X25519MLKEM768;",
        "ssl_ecdh_curve X25519MLKEM768:X25519;",
    ),
    ("tls-hybrid-not-first", "openssl.cnf", "Groups = x25519:X25519MLKEM768", "Groups = X25519MLKEM768:x25519"),
    ("tls-hybrid-not-first", "server.js", "ecdhCurve: 'X25519:X25519MLKEM768',", "ecdhCurve: 'X25519MLKEM768:X25519',"),
    (
        "tls-hybrid-not-first",
        "server.go",
        "CurvePreferences: []tls.CurveID{tls.X25519, tls.X25519MLKEM768},",
        "CurvePreferences: []tls.CurveID{tls.X25519MLKEM768, tls.X25519},",
    ),
    ("tls-pq-no-fallback", "nginx.conf", "ssl_ecdh_curve X25519MLKEM768;", "ssl_ecdh_curve X25519MLKEM768:X25519;"),
    (
        "tls-pq-no-fallback",
        "openssl.cnf",
        "Groups = X25519MLKEM768:SecP256r1MLKEM768",
        "Groups = X25519MLKEM768:x25519",
    ),
    ("tls-pq-no-fallback", "server.ts", 'ecdhCurve: "X25519MLKEM768",', 'ecdhCurve: "X25519MLKEM768:X25519",'),
    (
        "tls-pq-no-fallback",
        "server.go",
        "CurvePreferences: []tls.CurveID{tls.X25519MLKEM768},",
        "CurvePreferences: []tls.CurveID{tls.X25519MLKEM768, tls.X25519},",
    ),
    (
        "ssh-kex-hybrid-not-first",
        "sshd_config",
        "KexAlgorithms curve25519-sha256,mlkem768x25519-sha256",
        "KexAlgorithms mlkem768x25519-sha256,curve25519-sha256",
    ),
    (
        "ssh-kex-no-fallback",
        "sshd_config",
        "KexAlgorithms mlkem768x25519-sha256",
        "KexAlgorithms mlkem768x25519-sha256,curve25519-sha256",
    ),
    ("token-no-expiry", "auth.js", "jwt.sign({ sub: id }, secret);", "jwt.sign({ sub: id, exp: soon }, secret)"),
    (
        "token-no-expiry",
        "auth.py",
        'jwt.encode({"sub": "1"}, key, algorithm="RS256")',
        'jwt.encode({"sub": "1", "exp": exp}, k)',
    ),
    (
        "token-no-expiry",
        "auth.rb",
        'JWT.encode({ sub: "1" }, key, algorithm)',
        'JWT.encode({ exp: expiry, sub: "1" }, key, algorithm)',
    ),
    (
        "token-no-expiry",
        "auth.rb",
        'JWT.encode({ sub: "1", note: "exp" }, key, algorithm)',
        'JWT.encode({ sub: "1", :exp => expiry }, key, algorithm)',
    ),
    (
        "token-no-expiry",
        "auth.rb",
        'JWT.encode({ sub: "1", expiry_hint: 5 }, key, algorithm)',
        'JWT.encode({ sub: "1", "exp" => expiry }, key, algorithm)',
    ),
    (
        "token-no-expiry",
        "auth.php",
        """$token = JWT::encode(['sub' => '1'], $key, $algorithm);""",
        """$token = JWT::encode(['exp' => $expiry, 'sub' => '1'], $key, $algorithm);""",
    ),
    (
        "token-no-expiry",
        "auth.php",
        '$token = JWT::encode(["sub" => "exp"], $key, $algorithm);',
        '$token = JWT::encode(["sub" => "1", "exp" => $expiry], $key, $algorithm);',
    ),
]


@pytest.mark.parametrize(("rule_id", "file", "hit", "miss"), CASES)
def test_rule(rule_id: str, file: str, hit: str, miss: str) -> None:
    rule = RULES[rule_id]
    assert rule.applies_to(Path(file))
    assert any(p.search(hit) for p in rule.patterns), hit
    assert not any(p.search(miss) for p in rule.patterns), miss


def test_every_rule_has_a_case() -> None:
    assert {c[0] for c in CASES} == set(RULES)


def test_sample_app_has_exactly_the_expected_findings() -> None:
    from pq_readiness.scanner import scan

    found = {(f.path, f.line, f.rule.id) for f in scan(Path(__file__).parent / "fixtures" / "sample-app", load_rules())}
    assert found == {
        ("auth.py", 4, "rsa-keygen"),
        ("auth.py", 5, "jwt-rsa"),
        ("auth.py", 5, "token-no-expiry"),
        ("nginx.conf", 2, "tls-legacy-protocol"),
        ("nginx.conf", 3, "tls-classical-groups"),
    }


@pytest.mark.parametrize(
    "line",
    [
        "ssl_ecdh_curve X25519MLKEM768:X25519;",
        "ssl_ecdh_curve X25519:prime256v1;",
        "ssl_ecdh_curve X25519:X25519MLKEM768;",
        "ssl_ecdh_curve X25519MLKEM768;",
    ],
)
def test_each_group_list_gets_at_most_one_key_exchange_rule(line: str) -> None:
    """A list is either fine, classical-only, hybrid-not-first or without fallback: never two of them."""
    ids = {"tls-classical-groups", "tls-hybrid-not-first", "tls-pq-no-fallback"}
    hits = [i for i in ids if any(p.search(line) for p in RULES[i].patterns)]
    assert len(hits) <= 1, hits
