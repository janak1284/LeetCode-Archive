class Solution(object):
    def twoSum(self, nums, target):
        """
        :type nums: List[int]
        :type target: int
        :rtype: List[int]
        """
        seen = {}
        for i,val in enumerate(nums):
            complement = target - val
            if complement in seen:
                return [seen[complement],i]
            seen[val] = i

            
        