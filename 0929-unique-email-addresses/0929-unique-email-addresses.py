class Solution(object):
    def numUniqueEmails(self, emails):
        """
        :type emails: List[str]
        :rtype: int
        """
        seen = set()
        for email in emails:
            local,domain = email.split("@")
            if '+' in local:
                local = local[:local.find('+')]
            local = local.replace(".","")
            seen.add(local+"@"+domain)
        return len(seen)
            
            
