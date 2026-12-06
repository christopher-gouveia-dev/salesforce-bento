/**
 * @Description : Controller of the public bento (LWC bentoWall): the latest visible cases (BentoCase__mdt).
 * @Version : 1.0.0
 * @Commentary : Called by the site guest user, access granted by the Bento_Guest permission set.
 *               Not cacheable: a case must appear as soon as it is deployed.
 */
public with sharing class Bento_Ctrl {
    private static final Integer MAX_CASES = 60;

    // Tests set it: custom metadata records cannot be inserted
    @TestVisible
    private static List<BentoCase__mdt> testRecords;

    @AuraEnabled
    public static List<BentoItem> getCases() {
        List<BentoCase__mdt> records = testRecords != null ? testRecords : [
            SELECT DeveloperName, Title__c, Logo__c, Width__c, Height__c, Comment__c, AuthorName__c, LinkedInUrl__c, Photo__c
            FROM BentoCase__mdt
            WHERE IsHidden__c = false
            WITH USER_MODE
            ORDER BY SubmittedAt__c DESC
            LIMIT :MAX_CASES
        ];
        List<BentoItem> cases = new List<BentoItem>();
        for (BentoCase__mdt record : records) {
            BentoItem item = new BentoItem();
            item.key = record.DeveloperName;
            item.title = record.Title__c;
            item.logo = record.Logo__c;
            item.width = record.Width__c == 2 ? 2 : 1;
            item.height = record.Height__c == 2 ? 2 : 1;
            item.comment = record.Comment__c;
            item.authorName = record.AuthorName__c;
            item.linkedInUrl = record.LinkedInUrl__c;
            item.photo = record.Photo__c;
            cases.add(item);
        }
        return cases;
    }

    public class BentoItem {
        @AuraEnabled
        public String key;
        @AuraEnabled
        public String title;
        @AuraEnabled
        public String logo;
        @AuraEnabled
        public Integer width;
        @AuraEnabled
        public Integer height;
        @AuraEnabled
        public String comment;
        @AuraEnabled
        public String authorName;
        @AuraEnabled
        public String linkedInUrl;
        @AuraEnabled
        public String photo;
    }
}
