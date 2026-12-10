import math

def hello_world():
    """Hello World function"""
    print("Hello, World!")

def int_to_binary_str(n: int) -> str:
    return bin(n, 32)[2:] 

def is_substring(s: str, t: str) -> bool:
    # s = 'abd'
    # t = 'abcde'
    i = 0
    for c in t:
        if len(s) <= i:
            return True
        if c == s[i]:
            i += 1
    return len(s) <= i

def fizz_buzz(n: int) -> list[str]:
    l = []
    for i in range(1, n + 1):
        s = ''
        if i % 3 == 0:
            s = 'Fizz'
        if i % 5 == 0:
            s += 'Buzz'
        val =  s if len(s) > 0 else str(i) # len(s) > 0 ? s : str(i)
        l.append(val)
    return l

def third_max(nums: list[int]) -> int:
    nums_sorted = sorted(set(nums))
    if len(nums_sorted) > 2:
        return nums_sorted[-3]
    else:
        return nums_sorted[-1]


def constructRectangle(area: int) -> list[int]:
    w = int(math.sqrt(area))
    while area % w:
        w -= 1
    return [area//w, w]


def two_sum(nums: list[int], target: int) -> list[int]:
    # s = two_sum([2,11,7,15], 9)
    nums_index = [(v, index) for index, v in enumerate(nums)]
    INDEX = 1
    VAL = 0
    nums_index = sorted(nums_index)
    l = 0
    r = len(nums_index) - 1
    while l != r:
        current_sum = nums_index[l][VAL] + nums_index[r][VAL]
        if current_sum > target:
            r -= 1
        elif current_sum < target:
            l += 1
        else:
            return [nums_index[l][INDEX], nums_index[r][INDEX]]
    return None
 
def isValidParentheses(s: str) -> bool:
    compare = {')': '(', '}': '{', ']': '['}
    stack = []
    for c in s:
        if c in compare.values():          # opening bracket
            stack.append(c)
        elif c in compare:                 # Characters differ – compute edit distance from delete, insert, replaceclosing bracket
            if not stack or stack[-1] != compare[c]:
                return False
            stack.pop()

    return not stack

# Definition for singly-linked list.
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next
class Solution:
    def reverseList(self, head):
        prev = None  # Initialize prev as None
        curr = head  # Start with curr at the head of the list

        while curr:
            temp = curr.next  # Store the next node
            curr.next = prev  # Reverse the pointer
            prev = curr       # Move prev forward
            curr = temp      # Move curr forward

        return prev  # prev is the new head of the reversed list

def merge_intervals(intervals: list[list[int]]) -> list[list[int]]:
    intervals.sort()  # Sort by start time
    merged_intervals = []
    l = intervals[0][0]
    r = intervals[0][1]
    for interval in intervals:
        if interval[0] <= r:
            r = interval[1] if interval[1] > r else r # set upper boundary
        elif interval[0] > r:
            merged_intervals.append([l,r])
            l = interval[0]
            r = interval[1]
    merged_intervals.append([l,r])
    return merged_intervals

def groupAnagrams(strs: list[str]) -> list[list[str]]:
        anagrams = {}
        for s in strs:
            s_sorted = ''.join(sorted(s))
            if s_sorted in anagrams:
                anagrams[s_sorted].append(s)
            else:
                anagrams[s_sorted] = [s]
        return list(anagrams.values())

def maxProfit(prices: list[int]) -> int:
        low = prices[0]
        high = prices[0]
        max_profit = 0
        for price in prices:
            if price < low: # always set lowest price
                low = price
            if price - low > max_profit:
                high = price
                max_profit = high - low # only apply profit when math works
        return max_profit

def bubble_sort(arr):
    n = len(arr)

    for i in range(n):
        swapped = False

        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True

        if not swapped:
            break

    return arr

def checkOriginalEnds(derived: list[int], original: list[int]) -> bool:
    for i in range(len(derived)):
        original.append(original[i] ^ derived[i])
    return original[0] == original[-1]


def doesValidArrayExist(derived: list[int]) -> bool:
    # from inversion property of XOR 
    # derived[i] = original[i] ^ original[i + 1]
    # original[i + 1] = original[i] ^ derived[i]
    return sum(derived) % 2 == 0
    check_for_zero = checkOriginalEnds(derived, [0])
    check_for_one = checkOriginalEnds(derived, [1])

    return check_for_zero or check_for_one

def reverseBits(n: int) -> int:
    result = 0
    for i in range(32):
        print(result)
        result <<= 1
        result |= n & 1
        n >>= 1
    return result

def countSegments(s: str) -> int:
    return len(s.split())

def islandPerimeter(grid: list[list[int]]) -> int:
    r_len = len(grid)
    c_len = len(grid[0])
    perimeter = 0
    for r in range(r_len):
        for c in range(c_len):
            if grid[r][c] == 1:
                # north, south, east, west
                n = 1 if r - 1 < 0 else not grid[r - 1][c] 
                s = 1 if r + 1 > r_len - 1 else not grid[r + 1][c] 
                e = 1 if c + 1 > c_len - 1 else not grid[r][c + 1] 
                w = 1 if c - 1 < 0 else not grid[r][c - 1] 
                perimeter += (n + s + e + w)
    return perimeter
def combinationSum(candidates: list[int], target: int) -> list[list[int]]:
    combinations = []
    def make_combination(idx: int, candidate: list[int], total: int):
        if total == target:
            # add found candidate
            combinations.append(candidate.copy())
            return
        if total > target or idx >= len(candidates):
            # invalid candidate
            return
        # current index
        candidate.append(candidates[idx])
        make_combination(idx, candidate, total + candidates[idx])
        # next index
        candidate.pop()
        make_combination(idx + 1, candidate, total)
    pass
    make_combination(0, [], 0)
    return combinations

def fractionToDecimal(numerator: int, denominator: int) -> str:
    i = numerator // denominator
    f = numerator / denominator
    if i == f:
        return str(i)
    else:
        return str(f) # incomplete

def minDistance(word1: str, word2: str) -> int:
    
    def edit_word(word1: str, word2: str, distance: int) -> int:
        word_long = max([word1, word2], key=len)
        word_short = min([word2, word1], key=len)
        
        print(word_long)
        print(word_short)
        print('----')
        min_distance = None
        if word_long == word_short:
            return distance
        if len(word_short) == 0:
            return distance + len(word_long)
        if word_long[0] == word_short[0]:
            no_change = edit_word(word_long[1:], word_short[1:], distance)
            min_distance = no_change
        else:
            delete_one_char = edit_word(word_long[1:], word_short, distance + 1)
            change_one_char = edit_word(word_long[1:], word_short[1:], distance + 1)
            min_distance = min(delete_one_char, change_one_char)
        return min_distance
    return edit_word(word1, word2, 0)

# Levenshtein distance algorithm
def minDistance2(word1, word2):
    """Dynamic programming solution"""
    row = len(word1) # row
    col = len(word2) # col
    # make 0ed out table of size (row+1) x (col+1)
    table = [[0] * (col + 1) for _ in range(row + 1)]

    # number rows and columns headers
    for r in range(row + 1):
        table[r][0] = r
    for c in range(col + 1):
        table[0][c] = c

    for r in range(1, row + 1):
        for c in range(1, col + 1): 
            if word1[r - 1] == word2[c - 1]:
                # Characters match → the longest common subsequence (LCS) length
                # at this point is the same as the LCS length one step up‑left.
                table[r][c] = table[r - 1][c - 1]
            else:
                # Characters differ – compute edit distance from delete, insert, replace
                delete = table[r - 1][c] # up in table
                insert = table[r][c - 1] # left in table
                replace = table[r - 1][c - 1] # diagonal in table
                table[r][c] = 1 + min(delete, insert, replace)
    return table[-1][-1]


def twoSumx(nums: list[int], target: int) -> list[int]:
        nums_index = [(v, i) for i, v in enumerate(nums)]
        INDEX = 1
        VAL = 0
        nums_index = sorted(nums_index)
        l = 0
        r = len(nums) - 1
        while l != r:
            if nums_index[l][VAL] + nums_index[r][VAL] < target:
                l += 1
            elif nums_index[l][VAL] + nums_index[r][VAL] > target:
                r -= 1
            elif nums_index[l][VAL] + nums_index[r][VAL] == target:
                return [nums_index[l][INDEX], nums_index[r][INDEX]]
        return None

def main():
    """Main function"""
    s = twoSumx([2,7,11,15], 9)

    print(s)



if __name__ == "__main__":
    main()