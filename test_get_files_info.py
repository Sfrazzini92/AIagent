from functions.get_files_info import get_files_info

results = get_files_info("calculator", ".")
print(results)

results = get_files_info("calculator", "pkg")
print(results)

results = get_files_info("calculator", "/bin")
print(results)

results = get_files_info("calculator", "../")
print(results)