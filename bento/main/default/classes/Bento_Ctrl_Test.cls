/**
 * @Description : Test class for Bento_Ctrl
 * @Version : 1.0.0
 */
@IsTest
public with sharing class Bento_Ctrl_Test {
    @IsTest
    static void testMapping() {
        List<BentoCase__mdt> records = new List<BentoCase__mdt>();
        for (Integer i = 0; i < 60; i++) {
            records.add(new BentoCase__mdt(DeveloperName = 'C' + i, Title__c = 'Title ' + i, Logo__c = '1F600', Width__c = 2, Height__c = null));
        }
        Bento_Ctrl.testRecords = records;

        List<Bento_Ctrl.BentoItem> cases = Bento_Ctrl.getCases();

        Assert.areEqual(60, cases.size(), 'Every record is returned');
        Assert.areEqual('Title 0', cases[0].title, 'Title mapped');
        Assert.areEqual(2, cases[0].width, 'Width mapped');
        Assert.areEqual(1, cases[0].height, 'Missing size falls back to 1');
    }

    @IsTest
    static void testQuery() {
        for (Bento_Ctrl.BentoItem item : Bento_Ctrl.getCases()) {
            Assert.isNotNull(item.title, 'Deployed records have a title');
        }
        Assert.isTrue(Bento_Ctrl.getCases().size() <= 60, 'Bounded list');
    }
}
