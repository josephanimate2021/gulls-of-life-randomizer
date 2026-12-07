# helper function that adds param2 to i unless stopped by my base case, which is helpful for finding the right rom address for a certain param in a table despite changes in the disasm code.
def find_address_for_param_helper(lineNumber, param, param2 = 4, i=0,c=0) -> int:
    return i - param if c == lineNumber else find_address_for_param_helper(lineNumber, param, param2, i + param2, c + 1)

# Finds an index in an array.
def value_in_index(arr: list, index: int):
    try:
        print("Yes, value is in index", arr[index])
        return True
    except:
        print("Things didn't go as expected.")
        return False