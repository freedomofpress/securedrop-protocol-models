#!/usr/bin/env python3

from sys import argv, stdin, exit
import re

def splitter(line):
  splitted = line.split(':')
  return (splitted[0], splitted[1].strip())

lines = list(map(splitter, stdin.readlines()))
if not lines:
  exit(0)

def subToken(token, line):
  (num, goal) = line
  if isinstance(token, str):
    return num if token in goal else None
  else:
    return num if token.search(goal) is not None else None

def matchAgainstList(priorityList, lines):
  for token in priorityList:
    try:
      return next(filter(bool, map(lambda line: subToken(token, line), lines)))
    except StopIteration:
      pass

re_keys = re.compile(r'^!?[\w_]+_Key\(')
re_signed_keys = re.compile(r'!KU\( sign\(<\'[\w-]+\'')
re_illegal_submission = re.compile(r'!Submission\(.+\'g\'(,|>)')
# The product of exactly ~sk_J_fetch, ~r, and ~x, in whatever order Tamarin
# prints the factors.
re_fetching_shared_secret = re.compile(
  r"!KU\( 'g'\^\((?=[^)]*~sk_J_fetch\b)(?=[^)]*~r\b)(?=[^)]*~x\b)~\w+\*~\w+\*~\w+\) \) @ #t4")
re_impossible_sub_id = re.compile(r'!Submission\([^,]+,\s*~(?!id\b)')

match = matchAgainstList([re_impossible_sub_id], lines)
if match is not None:
  print(match)
  exit(0)

match = None
if argv[1] == 'Auto_SecureChannelSources':
  match = matchAgainstList([
    '~~>',
    re.compile(r'^\(∃'),
    re.compile(r'Client_Out\( ~sess(\.\d*), \$Server(\.\d*), ~id(\.\d*)'),
    re.compile(r'^\(last'),
    re.compile(r'^(Client|Server)Source'),
    '!Submission',
    'KU( senc',
  ], lines)
elif argv[1] == 'Easy_FetchStartNewsroomEquality':
  match = matchAgainstList([
    'Submi',
  ], lines)
elif argv[1] == 'Auto_FetchingSharedSecretSecrecySourceSubmission':
  match = matchAgainstList([
    re_illegal_submission,
    re.compile(r'∃.+Reveal'),
    '!KU( ~r',
    '!KU( ~sk_J',
    '!KU( ~x',
    '!KU( ~sk_NR_sig',
    re.compile(r'!Submission\(.+\) ▶. #t1'),
    '!KU( sign(<\'j-sig-ltk\', pk_J_apke, pk_J_fetch>, ~',
    '!KU( sign(<\'nr-sig\',',
    re_fetching_shared_secret,
    'splitEqs(4)',
  ], lines)
elif argv[1] == 'Auto_FetchingSharedSecretSecrecyJournalistSubmission':
  match = matchAgainstList([
    re_illegal_submission,
    re.compile(r'∃.+Reveal'),
    re.compile(r"!KU\( 'g'\^\(~r\*~x\*kdf\(<'sourcefetchkey', ~passphrase, \$NR(\.\d+)?>\)\) \) @ #t5"),
    'splitEqs(4)',
  ], lines)
elif argv[1] == 'Auto_FetchingChallengeSecrecy':
  match = matchAgainstList([
    re_illegal_submission,
    '∃',
    'senc(~id,',
    re.compile(r'Client_Out\(.+~id'),
    re.compile(r'!Submission.+ ▶. #t1'),
    '!KU( ~id )',
    re.compile(r'!KU\( kdf\(<\$[^,]+, \'g\'\^'),
  ], lines)
elif argv[1] == 'Executability':
  match = matchAgainstList([
    # Pin down the lemma's own epoch first: who started it, then the (single)
    # transition that ended it.
    re.compile(r'^!Epoch\( ~epoch \)'),
    re.compile(r'^EpochState\( ~epoch \)'),
    # The lemma allows only four sessions: identify any new session with one
    # of them as soon as it appears, rather than exploring a fifth.
    re.compile(r'^\(~sess'),
    # Key premises have a single source each, and close degenerate branches
    # (e.g. a fetching key of `one`) immediately.
    re_keys,
    '!Journalist_Enrolled',
    # Then the protocol flow, in the order of the pre-epoch proof.
    'SourceResponded(',
    re.compile(r'^Journalist_Recv\('),
    'Client_Out(',
    'Client_In(',
    'FetchToken(',
    '!Submission(',
    'MessageSpace(',
    # Only adversary knowledge is left.  Take the signatures before the bare
    # public keys: a signature has one honest source, which also fixes the key
    # it covers, whereas `!KU( pk(x) )` splits over every kind of key.
    re_signed_keys,
    re.compile(r'^!KU\( pk\(~'),
  ], lines)
elif argv[1] == 'Secrecy_SourceSubmission':
  match = matchAgainstList([
    re_illegal_submission,
    'Reveal_Newsroom_Key',
    'Reveal_Journalist_SIG_Key',
    '!LongTerm',
    '!Public',
    '!KU( sign(<\'nr-sig\'',
    '!KU( sign(<\'j-sig-stk\'',
    '!KU( sign(<\'j-sig-ltk\'',
    '!Submission',
    '!KU( ~m',
    '∀',
    re.compile(r'Client_Out\(.+~id \)'),
    '∃',
  ], lines)
elif argv[1] == 'Secrecy_JournalistSubmission':
  match = matchAgainstList([
    '!Journalist_Enrolled',
    '!LongTerm_Journalist_APKE_Key',
    re_illegal_submission,
    '!KU( ~m )',
    'Fetched( ~id ) @ #x',
    re.compile(r'Client_Out\(.+~id \)'),
    re.compile(r'!Submission\( \$Server'),
    '!LongTerm_Source',
    re.compile(r'^\(*∃'),
    re.compile(r'^\(*∀'),
  ], lines)
elif argv[1].startswith('Agreement_'):
  match = matchAgainstList([
    re_illegal_submission,
    re.compile(r'∃.+Reveal'),
    re_keys,
    'APKE_Enc',
    re_signed_keys,
    re.compile(r'(Source|Journalist)Responded'),
  ], lines)
elif argv[1] == 'Easy_SessionSecrecy':
  match = matchAgainstList([
    re.compile(r'(Source|Journalist)(Queried|Responded)'),
    '!KU( ~sess )',
  ], lines)
elif argv[1] == 'Easy_EphemeralDHSecrecy':
  match = matchAgainstList([
    'ClassicSecret',
    '!KU( ~',
  ], lines)
elif argv[1] == 'Easy_SubmissionEquality':
  match = matchAgainstList([
    'Submi',
  ], lines)

if match is not None:
  print(match)
