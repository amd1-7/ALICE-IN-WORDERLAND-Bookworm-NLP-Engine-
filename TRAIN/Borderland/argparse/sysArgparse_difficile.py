import argparse

parser = argparse.ArgumentParser(description='Script permettant sois danalyser ou de resumer')

parser.add_argument('id',type=int,default=None,help="L'id du livre")
parser.add_argument('--action',type=str,required=True,choices=['lexdiv','summarize'],help="Les actions possible['lexdiv','summarize']")

arg = parser.parse_args()


if arg.action == 'lexdiv':
    print('text analysé pour:',arg.id)
if arg.action == 'summarize':
    print('text résumé pour:',arg.id)