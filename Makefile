# Discord Bot プロジェクト Makefile

.PHONY: help install run test clean security-check clean-secrets

help:
	@echo "利用可能なコマンド:"
	@echo "  install        - 依存関係をインストール"
	@echo "  run           - Botを起動"
	@echo "  test          - テストを実行"
	@echo "  clean         - 一時ファイルをクリーンアップ"
	@echo "  security-check - ハードコーディングされた秘密情報をスキャン"
	@echo "  clean-secrets - Git secretsをスキャン"

install:
	pip install -r requirements.txt

run:
	python main.py

test:
	python -m pytest tests/ -v

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/

security-check:
	@echo "ハードコーディングされた秘密情報をスキャン中..."
	@grep -r -E '(api_key|secret_key|password|token|credential).*=' --include='*.py' --include='*.js' --include='*.ts' . || echo "秘密情報は見つかりませんでした"
	@echo "認証情報のハードコーディングをスキャン中..."
	@grep -r -E '(MTQy|GRGSzz|[0-9]{17,})' --include='*.py' --include='*.js' --include='*.ts' . || echo "ハードコーディングされた認証情報は見つかりませんでした"

clean-secrets:
	@echo "Git secretsをスキャン中..."
	@if command -v git-secrets >/dev/null 2>&1; then \
		git secrets --scan; \
	else \
		echo "git-secretsがインストールされていません。https://github.com/awslabs/git-secrets を参照してください。"; \
	fi
