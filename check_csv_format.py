print("=== CSVファイルの形式確認 ===\n")

# movies_100k.csv の最初の5行を表示
print("1. movies_100k.csv の最初の5行:")
print("-" * 80)
try:
    with open('data/movies_100k.csv', 'r', encoding='latin-1') as f:
        for i, line in enumerate(f):
            if i < 5:
                print(f"行{i+1}: {line.strip()}")
            else:
                break
except Exception as e:
    print(f"エラー: {e}")

print("\n" + "=" * 80 + "\n")

# ratings_100k.csv の最初の5行を表示
print("2. ratings_100k.csv の最初の5行:")
print("-" * 80)
try:
    with open('data/ratings_100k.csv', 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if i < 5:
                print(f"行{i+1}: {line.strip()}")
            else:
                break
except Exception as e:
    print(f"エラー: {e}")