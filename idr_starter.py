from dnslib import DNSRecord, DNSHeader, DNSBuffer, DNSQuestion, RR, QTYPE, RCODE
from socket import socket, SOCK_DGRAM, AF_INET








"""
There are 13 root servers defined at https://www.iana.org/domains/root/servers
"""




def CacheDups(cache):
  
  
  return



ROOT_SERVER = "199.7.83.42"    # ICANN Root Server
DNS_PORT = 53
def get_dns_record(udp_socket, domain:str, parent_server: str, record_type,Info, CacheInfo):
  q = DNSRecord.question(domain, qtype = record_type)
  q.header.rd = 0   # Recursion Desired?  NO
  #print("DNS query", repr(q))
  udp_socket.sendto(q.pack(), (parent_server, DNS_PORT))
  pkt, _ = udp_socket.recvfrom(8192)
  buff = DNSBuffer(pkt)
 
  """
  RFC1035 Section 4.1 Format
 
  The top level format of DNS message is divided into five sections:
  1. Header
  2. Question
  3. Answer
  4. Authority
  5. Additional
  """
 
  header = DNSHeader.parse(buff)
  #print("DNS header", repr(header))
  if q.header.id != header.id:
    print("Unmatched transaction")
    return
  if header.rcode != RCODE.NOERROR:
    print("Query failed try a different Domain")
    return ["Fail",""]








  # Parse the question section #2
  for k in range(header.q):
    q = DNSQuestion.parse(buff)
    #print(f"Question-{k} {repr(q)}")
   
  # Parse the answer section #3
  for k in range(header.a):
    a = RR.parse(buff)
    #print(f"Answer-{k} {repr(a)}")
    if (QTYPE[a.rtype] == record_type) or (QTYPE[a.rtype] == "CNAME"):
      if parent_server not in Info["Authoritative Server(s)"]:
        Info["Authoritative Server(s)"].append(str(parent_server))
        CacheInfo["Authoritative Server(s)"].append(str(parent_server))

      #cache[str(domain)] = str(a.rdata)

      if (QTYPE[a.rtype] == "CNAME"):
        Info["Aliases"].append(str(a.rdata))
        CacheInfo["Aliases"].append(str(a.rdata))
        return ["CNAME", a.rdata]
      Info["IP Address"] = a.rdata
      CacheInfo["IP Address"] = a.rdata
      return ["",""]
     
  # Parse the authority section #4
  for k in range(header.auth):
    auth = RR.parse(buff)
    if ((QTYPE[auth.rtype]==record_type) & (parent_server!="199.7.83.42")):
      if parent_server not in Info["TLD Server(s)"]:
        Info["TLD Server(s)"].append(str(parent_server))
        CacheInfo["TLD Server(s)"].append(str(parent_server))
    if ((QTYPE[auth.rtype]=="NS") & (record_type == "A")):
      Info["Authoritative Server(s)"].append(str(auth.rdata))
      CacheInfo["Authoritative Server(s)"].append(str(auth.rdata))
      return ["NS",auth.rdata]
    #print(f"Authority-{k} {repr(auth)}")
    #cache[str(domain)] = str(auth.rdata)
    return ["",auth.rdata]
   
     
  # Parse the additional section #5
  for k in range(header.ar):
    adr = RR.parse(buff)
    #print(f"Additional-{k} {repr(adr)} Name: {adr.rname}")








 
if __name__ == '__main__':
  val = 1
  server = ROOT_SERVER
  type = "NS"
  domain = ""
  Info = {
    "TLD Server(s)":[],
    "Authoritative Server(s)":[],
    "IP Address":"",
    "Aliases":[]
    }
  # Create a UDP socket
  sock = socket(AF_INET, SOCK_DGRAM)
  cache = []
  while True:
    server = ["",ROOT_SERVER]
    type = "NS"
    domain = ""
    Info = {
    "TLD Server(s)":[],
    "Authoritative Server(s)":[],
    "IP Address":"",
    "Aliases":[]
    }
    domain_name = input("Enter a domain name or .exit > ")
    OGDomain_Name = domain_name
    override = False
    fail = False
    if domain_name == '.exit':
       break
    elif domain_name == '.list':
      fail = True
      for LN in range(len(cache)):
        print(str(LN) + " " + str(cache[LN]))
    elif domain_name == '.clear':
      fail = True
      cache = []
    elif domain_name == '.remove':
      fail = True
      if cache == []:
        print("The cache is empty already")
      else:
        num = input("What number do you want deleted ")
        while int(num) > len(cache):
          num = input("What number do you want deleted (Select a number lower than " + str(len(cache)) + ") ")
        del cache[int(num)]    
    else:
      domain_name_split = domain_name.split(".")
      while Info["IP Address"] == "":
        CacheInfo = {
        "TLD Server(s)":[],
        "Authoritative Server(s)":[],
        "IP Address":"",
        "Aliases":[]
        }
        if server[0] == "Fail":
          fail = True
          break
        type = "NS"
        domain_name_split = domain_name.split(".")
        domain_name_split2 = domain_name.split(".")
        for x in range(3):
          FromCache = False
          if x == 0:
            domain = (domain_name_split[len(domain_name_split)-1])
          if x == 1:
            domain = (domain_name_split[len(domain_name_split)-1] + "." + domain)
          if x == 2:
            domain = domain_name
            type = "A"
            if (len(domain_name.split(".")) == 2):
              override = True
          if len(domain_name_split) != 0:
            domain_name_split.pop()
          for numb in cache:
            if (numb["Domain_Name"] == domain) & (override == False):
              print("Information Taken From Cache")
              for a in numb["Information"]["TLD Server(s)"]:
                if a not in Info["TLD Server(s)"]:
                  Info["TLD Server(s)"].append(a)
              for b in numb["Information"]["Authoritative Server(s)"]:
                if b not in Info["Authoritative Server(s)"]:
                  Info["Authoritative Server(s)"].append(b)
              if numb["Information"]["IP Address"] != "":
                Info["IP Address"] = (numb["Information"]["IP Address"])
                FromCache = True
                break
              for c in numb["Information"]["Aliases"]:
                if c not in Info["Aliases"]:               
                  Info["Aliases"].append(c)
                  domain_name = c[:-1]
              FromCache = True
              break
          if Info["IP Address"] != "":
            break
          if FromCache == False:
            print(domain)
            print("DNS Query for Information")
            server = get_dns_record(sock, domain, str(server[1]), type, Info, CacheInfo)
            if server[0] == "Fail":
              break
            if server[0] == "CNAME":
              domain_name = (str(Info["Aliases"][len(Info["Aliases"])-1]))[:-1]
              server = ["",ROOT_SERVER]

            while server[0] == "NS":
              server = get_dns_record(sock, domain ,str(server[1]), "A", Info, CacheInfo)

            tooCache = True
            for z in range(len(cache)):
              if domain == cache[z]["Domain_Name"]:
                tooCache = False
            if tooCache == True:   
              tempdict = {"Domain_Name": domain, "Information": CacheInfo}
              cache.append(tempdict)
              tempdict = {}
    if fail == False:
      print("The following is all the servers and the IP address of: " + OGDomain_Name)
      print(Info)
 
  sock.close()
 #learn-prod-62602d8f2901b-956042519.us-east-1.elb.amazonaws.com





